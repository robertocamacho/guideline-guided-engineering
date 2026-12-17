"""Regression checks for half-open occupancy at seeded reservation boundaries."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from meeting_rooms.api import ROOT
from meeting_rooms.persistence import Store


def test_reported_client_call_fits_between_seed_reservations(client: TestClient) -> None:
    weekly_sync = client.get("/api/reservations/r-001").json()
    design_review = client.get("/api/reservations/r-002").json()
    response = client.post(
        "/api/reservations",
        json={
            "room_id": "andes",
            "date": "2027-03-15",
            "start": "10:00",
            "end": "10:30",
            "title": "Client call",
            "attendees": 4,
        },
    )
    assert response.status_code == 201
    assert response.headers["content-type"] == "application/json"
    reservation = response.json()
    assert reservation == {
        "id": reservation["id"],
        "room_id": "andes",
        "date": "2027-03-15",
        "start": "10:00",
        "end": "10:30",
        "title": "Client call",
        "attendees": 4,
        "status": "active",
    }
    assert client.get(f"/api/reservations/{reservation['id']}").json() == reservation
    assert client.get("/api/reservations/r-001").json() == weekly_sync
    assert client.get("/api/reservations/r-002").json() == design_review


def test_adjacent_gap_is_both_free_and_available(client: TestClient) -> None:
    free = client.get("/api/rooms/andes/free-intervals?date=2027-03-15").json()
    assert {"start": "10:00", "end": "10:30"} in free["intervals"]
    response = client.get("/api/availability?date=2027-03-15&start=10:00&end=10:30&attendees=4")
    assert response.status_code == 200
    assert {"id": "andes", "name": "Andes", "capacity": 8} in response.json()["rooms"]


def test_reschedule_can_start_at_another_reservations_end(client: TestClient) -> None:
    previous = client.get("/api/reservations/r-002").json()
    response = client.patch("/api/reservations/r-002", json={"start": "10:00", "end": "10:30"})
    assert response.status_code == 200
    assert response.json() == {**previous, "start": "10:00", "end": "10:30"}
    assert client.get("/api/reservations/r-002").json() == response.json()
    assert client.get("/api/reservations/r-001").json()["end"] == "10:00"


@pytest.mark.parametrize(
    ("start", "end", "expected"),
    [
        ("08:30", "08:45", False),
        ("08:45", "09:00", False),
        ("08:45", "09:15", True),
        ("09:00", "10:00", True),
        ("09:15", "09:45", True),
        ("08:45", "10:15", True),
        ("09:45", "10:15", True),
        ("10:00", "10:15", False),
        ("10:00", "10:30", False),
        ("10:00", "10:45", True),
        ("11:30", "11:45", False),
        ("13:00", "14:00", False),
    ],
)
def test_seed_occupancy_obeys_half_open_boundaries(
    tmp_path: Path, start: str, end: str, expected: bool
) -> None:
    store = Store(tmp_path, ROOT / "fixtures/seed.json")
    with store.transaction() as session:
        assert session.occupied("andes", "2027-03-15", start, end) is expected
