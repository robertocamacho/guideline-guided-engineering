"""Exercise start.sh in real processes, including restart and directory reset."""

import os
import shutil
import socket
import subprocess
import time
from contextlib import contextmanager

import httpx

from backend.app import ROOT, WEEKDAYS


@contextmanager
def running(data_dir, port):
    with (
        subprocess.Popen(
            [str(ROOT / "start.sh")],
            cwd=ROOT,
            env={
                **os.environ,
                "HOST": "127.0.0.1",
                "PORT": str(port),
                "DATA_DIR": str(data_dir),
            },
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        ) as process,
        httpx.Client(
            base_url=f"http://127.0.0.1:{port}", timeout=2, trust_env=False
        ) as client,
    ):
        try:
            for _ in range(100):
                if process.poll() is not None:
                    raise AssertionError(process.stdout.read().decode())
                try:
                    if client.get("/api/rooms").status_code == 200:
                        break
                except httpx.TransportError:
                    pass
                time.sleep(0.05)
            else:
                raise AssertionError("The server did not become ready.")
            yield client
        finally:
            process.terminate()
            process.wait(timeout=10)


def test_real_process_restart_and_reset(tmp_path):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    data_dir = tmp_path / "custom-data"
    with running(data_dir, port) as first:
        assert first.get("/").status_code == 200
        assert len(first.get("/api/rooms").json()["rooms"]) == 4
        room = {"id": "runtime", "name": "Runtime", "capacity": 2}
        assert first.post("/api/rooms", json=room).status_code == 201
        created = first.post(
            "/api/reservations",
            json={
                "room_id": "runtime",
                "date": "2027-03-15",
                "start": "08:00",
                "end": "08:15",
                "title": "Persistence",
                "attendees": 2,
            },
        ).json()
        weekly = {day: [{"start": "06:00", "end": "22:00"}] for day in WEEKDAYS}
        assert (
            first.put(
                "/api/rooms/runtime/schedule", json={"weekly": weekly}
            ).status_code
            == 200
        )
        assert (
            first.put(
                "/api/rooms/runtime/exceptions/2027-03-19", json={"intervals": []}
            ).status_code
            == 200
        )
        moved = first.patch(
            f"/api/reservations/{created['id']}",
            json={"date": "2027-03-18", "start": "06:00", "end": "06:15"},
        )
        assert moved.status_code == 200
        created = moved.json()
        assert (
            first.post(f"/api/reservations/{created['id']}/cancel").json()["status"]
            == "cancelled"
        )
    assert {p.name for p in data_dir.iterdir()} == {"rooms.sqlite3"}
    with running(data_dir, port) as second:
        assert second.get("/api/rooms/runtime").json() == room
        assert second.get("/api/rooms/runtime/schedule").json() == {
            "room_id": "runtime",
            "weekly": weekly,
        }
        assert second.get("/api/rooms/runtime/exceptions").json() == {
            "room_id": "runtime",
            "exceptions": [{"date": "2027-03-19", "intervals": []}],
        }
        assert second.get(f"/api/reservations/{created['id']}").json() == {
            **created,
            "status": "cancelled",
        }
        next_booking = second.post(
            "/api/reservations",
            json={
                key: value
                for key, value in created.items()
                if key not in {"id", "status"}
            },
        ).json()
        assert next_booking["id"] != created["id"]
    shutil.rmtree(data_dir)
    with running(data_dir, port) as reset:
        assert len(reset.get("/api/rooms").json()["rooms"]) == 4
        assert reset.get("/api/rooms/runtime").status_code == 404
        assert reset.get("/api/rooms/andes/exceptions").json()["exceptions"] == [
            {"date": "2027-03-17", "intervals": []}
        ]
        assert (
            len(reset.get("/api/reservations?date=2027-03-15").json()["reservations"])
            == 8
        )
