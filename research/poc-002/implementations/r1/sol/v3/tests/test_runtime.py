"""Exercise the delivered start script, built assets, restart and directory reset."""

import os
import shutil
import socket
import subprocess
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import httpx2

from meeting_rooms.api import ROOT


@contextmanager
def running_server(directory: Path) -> Iterator[httpx2.Client]:
    """Own server and client in one process tree, on an ephemeral loopback port."""
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    environment = {**os.environ, "DATA_DIR": str(directory), "HOST": "127.0.0.1", "PORT": str(port)}
    with subprocess.Popen(  # noqa: S603 -- fixed project executable, no shell or user arguments.
        [str(ROOT / "start.sh")], env=environment, cwd=ROOT
    ) as process:
        try:
            with httpx2.Client(base_url=f"http://127.0.0.1:{port}", trust_env=False) as client:
                for _ in range(100):
                    try:
                        if client.get("/api/rooms").status_code == 200:
                            break
                    except httpx2.ConnectError:
                        time.sleep(0.05)
                else:
                    raise RuntimeError("Local server did not become ready")
                yield client
        finally:
            process.terminate()
            process.wait(timeout=10)


def test_start_built_ui_durability_and_reset(tmp_path: Path) -> None:
    directory = tmp_path / "office data"
    with running_server(directory) as client:
        index = client.get("/")
        assert index.status_code == 200
        assert index.headers["content-type"].startswith("text/html")
        assert '<div id="root"></div>' in index.text
        assert client.get("/fixtures/seed.json").status_code == 404
        assert client.get("/requirements/initial.md").status_code == 404
        assert (
            client.post(
                "/api/rooms", json={"id": "runtime", "name": "Runtime", "capacity": 3}
            ).status_code
            == 201
        )
        assert client.post("/api/reservations/r-001/cancel").status_code == 200
    assert (directory / "reservations.sqlite3").is_file()
    with running_server(directory) as restarted:
        assert restarted.get("/api/rooms/runtime").status_code == 200
        assert restarted.get("/api/reservations/r-001").json()["status"] == "cancelled"
    shutil.rmtree(directory)
    with running_server(directory) as reset:
        assert reset.get("/api/rooms/runtime").status_code == 404
        assert reset.get("/api/reservations/r-001").json()["status"] == "active"
