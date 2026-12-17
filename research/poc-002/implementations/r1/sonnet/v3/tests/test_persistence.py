import hashlib
import json
import sqlite3
from dataclasses import replace
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from meeting_rooms.domain import Reservation
from meeting_rooms.main import DEFAULT_SEED_FILE, create_app
from meeting_rooms.repository import parse_reservation_sequence
from meeting_rooms.seed import DATABASE_FILE_NAME, open_database
from tests.support import booking


def require(reservation: Reservation | None) -> Reservation:
    assert reservation is not None
    return reservation


def snapshot(directory: Path) -> dict[str, str]:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(directory.iterdir())}


def test_first_start_creates_the_database_from_the_seed_and_nothing_else(data_dir):
    open_database(data_dir, DEFAULT_SEED_FILE)

    assert [p.name for p in data_dir.iterdir()] == [DATABASE_FILE_NAME]
    with sqlite3.connect(data_dir / DATABASE_FILE_NAME) as connection:
        assert connection.execute("SELECT COUNT(*) FROM rooms").fetchone() == (4,)
        assert connection.execute("SELECT COUNT(*) FROM reservations").fetchone() == (9,)


def test_first_start_stores_the_seeded_schedules_and_exceptions(data_dir):
    open_database(data_dir, DEFAULT_SEED_FILE)

    with sqlite3.connect(data_dir / DATABASE_FILE_NAME) as connection:
        assert connection.execute("SELECT COUNT(*) FROM room_schedules").fetchone() == (2,)
        assert connection.execute("SELECT COUNT(*) FROM calendar_exceptions").fetchone() == (2,)


def test_schedules_exceptions_and_reschedules_survive_a_restart(data_dir):
    monday_morning = {"intervals": [{"start": "09:00", "end": "10:00"}]}
    with TestClient(create_app(data_dir, static_dir=None)) as first:
        first.put("/api/rooms/huascaran/exceptions/2027-07-05", json=monday_morning)
        first.delete("/api/rooms/andes/exceptions/2027-03-17")
        first.patch("/api/reservations/r-001", json={"start": "09:15", "end": "10:15"})

    with TestClient(create_app(data_dir, static_dir=None)) as second:
        assert second.get("/api/rooms/huascaran/exceptions").json()["exceptions"] == [
            {"date": "2027-07-05", **monday_morning}
        ]
        assert second.get("/api/rooms/andes/exceptions").json()["exceptions"] == []
        assert second.get("/api/reservations/r-001").json()["start"] == "09:15"


def test_missing_data_directory_is_created_including_parents(tmp_path):
    nested = tmp_path / "a" / "b" / "data"

    open_database(nested, DEFAULT_SEED_FILE)

    assert (nested / DATABASE_FILE_NAME).is_file()


def test_data_survives_a_restart(data_dir):
    with TestClient(create_app(data_dir, static_dir=None)) as first:
        first.post("/api/rooms", json={"id": "kept", "name": "Kept", "capacity": 3})
        created = first.post("/api/reservations", json=booking(room_id="kept", attendees=2)).json()
        first.post(f"/api/reservations/{created['id']}/cancel")

    with TestClient(create_app(data_dir, static_dir=None)) as second:
        assert second.get("/api/rooms/kept").status_code == 200
        assert second.get(f"/api/reservations/{created['id']}").json()["status"] == "cancelled"
        assert len(second.get("/api/rooms").json()["rooms"]) == 5


def test_restart_does_not_reseed_over_existing_data(data_dir):
    with TestClient(create_app(data_dir, static_dir=None)) as first:
        first.post("/api/reservations/r-001/cancel")

    with TestClient(create_app(data_dir, static_dir=None)) as second:
        assert second.get("/api/reservations/r-001").json()["status"] == "cancelled"


def test_deleting_the_data_directory_resets_to_the_seed(data_dir):
    with TestClient(create_app(data_dir, static_dir=None)) as first:
        first.post("/api/reservations/r-001/cancel")
        first.post("/api/rooms", json={"id": "gone", "name": "Gone", "capacity": 3})
    (data_dir / DATABASE_FILE_NAME).unlink()
    data_dir.rmdir()

    with TestClient(create_app(data_dir, static_dir=None)) as second:
        assert second.get("/api/reservations/r-001").json()["status"] == "active"
        assert second.get("/api/rooms/gone").status_code == 404


def test_reads_do_not_change_stored_data(client, data_dir):
    before = snapshot(data_dir)

    client.get("/api/rooms")
    client.get("/api/rooms/andes")
    client.get(
        "/api/availability",
        params={"date": "2027-03-15", "start": "09:00", "end": "10:00", "attendees": "1"},
    )
    client.get("/api/rooms/andes/free-intervals", params={"date": "2027-03-15"})
    client.get("/api/reservations", params={"date": "2027-03-15"})
    client.get("/api/reservations/r-001")
    client.get("/api/reservations/r-404")
    client.get("/api/rooms/andes/schedule")
    client.get("/api/rooms/titicaca/exceptions")

    assert snapshot(data_dir) == before


def test_rejected_requests_do_not_change_stored_data(client, data_dir):
    before = snapshot(data_dir)

    client.post("/api/reservations", json=booking(start="09:00", end="10:00", date="2027-03-15"))
    client.post("/api/reservations", json=booking(attendees=99))
    client.post("/api/reservations", json=booking(room_id="nowhere"))
    client.post("/api/rooms", json={"id": "andes", "name": "Dup", "capacity": 1})
    client.post("/api/rooms", json={"id": "x"})
    client.put("/api/rooms/andes/schedule", json={"weekly": {"monday": []}})
    client.put("/api/rooms/andes/exceptions/2027-03-15", json={"intervals": []})
    client.delete("/api/rooms/andes/exceptions/2027-12-12")
    client.patch("/api/reservations/r-001", json={"start": "10:00", "end": "11:00"})
    client.patch("/api/reservations/r-005", json={"start": "10:00"})

    assert snapshot(data_dir) == before


def test_seed_fixture_is_not_modified_by_running_the_application(client):
    before = DEFAULT_SEED_FILE.read_bytes()

    client.post("/api/reservations/r-001/cancel")

    assert DEFAULT_SEED_FILE.read_bytes() == before
    assert len(json.loads(before)["reservations"]) == 9


def test_interrupted_first_start_leaves_no_database_and_is_retried(data_dir, tmp_path):
    broken_seed = tmp_path / "seed.json"
    broken_seed.write_text(
        '{"rooms": [{"id": "ab", "name": "A", "capacity": 1}], "reservations": [{"id": "bad"}]}'
    )

    with pytest.raises(KeyError):
        open_database(data_dir, broken_seed)

    assert not (data_dir / DATABASE_FILE_NAME).exists()
    open_database(data_dir, DEFAULT_SEED_FILE)

    assert (data_dir / DATABASE_FILE_NAME).is_file()


def test_failed_write_is_rolled_back(data_dir):
    database = open_database(data_dir, DEFAULT_SEED_FILE)

    def cancel_then_fail() -> None:
        with database.write() as store:
            store.mark_cancelled(require(store.find_reservation("r-001")))
            raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        cancel_then_fail()

    with database.read() as store:
        assert require(store.find_reservation("r-001")).status.value == "active"


def test_reservation_id_round_trip_only_for_canonical_ids():
    assert parse_reservation_sequence("r-001") == 1
    assert parse_reservation_sequence("r-1000") == 1000
    assert parse_reservation_sequence("r-01") is None
    assert parse_reservation_sequence("r-") is None
    assert parse_reservation_sequence("r-9" + "0" * 30) is None


def test_storing_a_reservation_without_a_stored_id_is_refused(data_dir):
    database = open_database(data_dir, DEFAULT_SEED_FILE)

    with database.write() as store:
        unsaved = replace(require(store.find_reservation("r-001")), id="not-an-id")
        with pytest.raises(ValueError, match="not a stored reservation id"):
            store.update_reservation(unsaved)
