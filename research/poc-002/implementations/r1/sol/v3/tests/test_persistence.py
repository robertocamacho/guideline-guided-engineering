"""Durability, zero-effect reads, rollback and concurrent writer invariants."""

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier

import pytest
from fastapi.testclient import TestClient

from meeting_rooms.api import ROOT, create_app
from meeting_rooms.contracts import NewReservation, Room
from meeting_rooms.errors import AppError
from meeting_rooms.persistence import Store
from meeting_rooms.service import ReservationsService


def test_restart_reads_and_repeated_cancel_leave_durable_state(tmp_path: Path) -> None:
    with TestClient(create_app(tmp_path)) as client:
        assert (
            client.post(
                "/api/rooms", json={"id": "durable", "name": "Durable", "capacity": 1}
            ).status_code
            == 201
        )
        cancelled = client.post("/api/reservations/r-001/cancel").json()
    database = tmp_path / "reservations.sqlite3"
    before = database.read_bytes()
    with TestClient(create_app(tmp_path)) as restarted:
        assert restarted.get("/api/rooms/durable").json()["name"] == "Durable"
        assert restarted.get("/api/reservations/r-001").json() == cancelled
        assert restarted.get("/api/rooms").status_code == 200
        assert restarted.get("/api/reservations?date=2027-03-15").status_code == 200
        assert (
            restarted.get(
                "/api/availability?date=2027-03-15&start=09:00&end=10:00&attendees=1"
            ).status_code
            == 200
        )
        assert restarted.get("/api/rooms/andes/free-intervals?date=2027-03-15").status_code == 200
        assert restarted.post("/api/reservations/r-001/cancel").json() == cancelled
    assert database.read_bytes() == before


def test_concurrent_bookings_have_one_winner(tmp_path: Path) -> None:
    service = ReservationsService(Store(tmp_path, ROOT / "fixtures/seed.json"))
    barrier = Barrier(2)
    request = NewReservation(
        room_id="andes",
        date="2027-03-18",
        start="08:00",
        end="09:00",
        title="Concurrent",
        attendees=1,
    )

    def book() -> str:
        barrier.wait()
        try:
            return service.book(request).status
        except AppError as error:
            return error.code

    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(book)
        second = executor.submit(book)
        results = sorted([first.result(), second.result()])
    assert results == ["active", "reservation_conflict"]
    with service.store.transaction() as session:
        assert len(session.reservations("2027-03-18")) == 1


def test_parallel_initialization_seeds_only_once(tmp_path: Path) -> None:
    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(Store, tmp_path, ROOT / "fixtures/seed.json")
        second = executor.submit(Store, tmp_path, ROOT / "fixtures/seed.json")
        first.result()
        store = second.result()
    with store.transaction() as session:
        assert len(session.rooms()) == 4
        assert len(session.reservations("2027-03-15")) == 8


def test_transaction_rolls_back_and_storage_failure_is_classified(tmp_path: Path) -> None:
    store = Store(tmp_path, ROOT / "fixtures/seed.json")

    def abort_write() -> None:
        with store.transaction(write=True) as session:
            session.add_room(Room(id="rollback", name="Rollback", capacity=1))
            raise RuntimeError("Abort")

    with pytest.raises(RuntimeError, match="Abort"):
        abort_write()
    with store.transaction() as session:
        assert session.room("rollback") is None
    with (
        pytest.raises(sqlite3.OperationalError, match="no such table"),
        store.transaction() as session,
    ):
        session.connection.execute("SELECT * FROM absent_table")


def test_lock_contention_is_transient_and_rolls_back(tmp_path: Path) -> None:
    store = Store(tmp_path, ROOT / "fixtures/seed.json")

    def attempt_write() -> None:
        with store.transaction() as session:
            session.connection.execute("PRAGMA busy_timeout = 1")
            session.add_room(Room(id="blocked", name="Blocked", capacity=1))

    with closing(sqlite3.connect(store.path)) as blocking:
        blocking.execute("BEGIN IMMEDIATE")
        with pytest.raises(AppError) as failure:
            attempt_write()
    assert failure.value.code == "storage_unavailable"
    assert failure.value.status == 503
    with store.transaction() as session:
        assert session.room("blocked") is None


def test_unexpected_failure_has_safe_json_shape(tmp_path: Path) -> None:
    app = create_app(tmp_path)
    with closing(sqlite3.connect(tmp_path / "reservations.sqlite3")) as connection:
        connection.execute("DROP TABLE reservations")
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/api/reservations?date=2027-03-15")
    assert response.status_code == 500
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {
        "error": {"code": "internal_error", "message": "An internal error occurred.", "field": None}
    }


def test_database_contains_no_side_effect_after_rejection(tmp_path: Path) -> None:
    with TestClient(create_app(tmp_path)) as client:
        before = (tmp_path / "reservations.sqlite3").read_bytes()
        assert (
            client.post(
                "/api/reservations",
                json={
                    "room_id": "andes",
                    "date": "2027-03-15",
                    "start": "09:00",
                    "end": "10:00",
                    "title": "Conflict",
                    "attendees": 1,
                },
            ).status_code
            == 409
        )
        assert (tmp_path / "reservations.sqlite3").read_bytes() == before


def test_cancellation_frees_adjacent_occupied_day(client: TestClient) -> None:
    assert client.post("/api/reservations/r-007/cancel").status_code == 200
    assert client.get("/api/rooms/huascaran/free-intervals?date=2027-03-15").json()[
        "intervals"
    ] == [{"start": "12:00", "end": "16:00"}]


def test_store_enforces_foreign_keys(tmp_path: Path) -> None:
    store = Store(tmp_path, ROOT / "fixtures/seed.json")
    with pytest.raises(sqlite3.IntegrityError), store.transaction(write=True) as session:
        session.connection.execute("DELETE FROM rooms WHERE id = ?", ("andes",))


def test_previous_database_requires_reset_without_migrating(tmp_path: Path) -> None:
    database = tmp_path / "reservations.sqlite3"
    with closing(sqlite3.connect(database)) as connection:
        connection.execute("CREATE TABLE rooms (id TEXT PRIMARY KEY, name TEXT, capacity INTEGER)")
    before = database.read_bytes()
    with pytest.raises(RuntimeError, match="reset DATA_DIR"):
        Store(tmp_path, ROOT / "fixtures/seed.json")
    assert database.read_bytes() == before
