"""T1 API acceptance with real SQLite, including exact fields and stable failures."""

import pytest
from fastapi.testclient import TestClient

BOOKING = {
    "room_id": "andes",
    "date": "2027-03-15",
    "start": "10:00",
    "end": "10:30",
    "title": "  Team's <plan>  ",
    "attendees": 8,
}


def test_seed_room_and_reservation_contracts(client: TestClient) -> None:
    response = client.get("/api/rooms")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {
        "rooms": [
            {"id": "andes", "name": "Andes", "capacity": 8},
            {"id": "atacama", "name": "Atacama", "capacity": 4},
            {"id": "huascaran", "name": "Huascarán", "capacity": 20},
            {"id": "titicaca", "name": "Titicaca", "capacity": 12},
        ]
    }
    assert client.get("/api/rooms/andes").json() == {"id": "andes", "name": "Andes", "capacity": 8}
    assert client.get("/api/reservations/r-001").json() == {
        "id": "r-001",
        "room_id": "andes",
        "date": "2027-03-15",
        "start": "09:00",
        "end": "10:00",
        "title": "Weekly sync",
        "attendees": 6,
        "status": "active",
    }


def test_register_trim_duplicate_and_rejected_state(client: TestClient) -> None:
    response = client.post(
        "/api/rooms", json={"id": "z-room", "name": "  Z room  ", "capacity": 200}
    )
    assert response.status_code == 201
    assert response.json() == {"id": "z-room", "name": "Z room", "capacity": 200}
    before = client.get("/api/rooms").json()
    duplicate = client.post(
        "/api/rooms", json={"id": "z-room", "name": "Replacement", "capacity": 1}
    )
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "room_exists"
    assert duplicate.json()["error"]["field"] == "id"
    assert client.get("/api/rooms").json() == before


def test_availability_capacity_and_seed_occupancy(client: TestClient) -> None:
    response = client.get("/api/availability?date=2027-03-15&start=09:00&end=10:00&attendees=4")
    assert response.json() == {
        "date": "2027-03-15",
        "start": "09:00",
        "end": "10:00",
        "attendees": 4,
        "rooms": [{"id": "titicaca", "name": "Titicaca", "capacity": 12}],
    }
    assert (
        client.get("/api/availability?date=2027-03-15&start=08:00&end=08:15&attendees=201").json()[
            "rooms"
        ]
        == []
    )


def test_book_adjacent_cancel_twice_and_rebook_with_new_id(client: TestClient) -> None:
    response = client.post("/api/reservations", json=BOOKING)
    assert response.status_code == 201
    reservation = response.json()
    assert reservation == {
        **BOOKING,
        "title": "Team's <plan>",
        "id": reservation["id"],
        "status": "active",
    }
    assert reservation["id"] not in {
        "r-001",
        "r-002",
        "r-003",
        "r-004",
        "r-005",
        "r-006",
        "r-007",
        "r-008",
        "r-009",
    }
    duplicate = client.post("/api/reservations", json=BOOKING)
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "reservation_conflict"
    cancelled = client.post(f"/api/reservations/{reservation['id']}/cancel")
    assert cancelled.json() == {**reservation, "status": "cancelled"}
    assert (
        client.post(f"/api/reservations/{reservation['id']}/cancel", json={}).json()
        == cancelled.json()
    )
    rebook = client.post("/api/reservations", json=BOOKING)
    assert rebook.status_code == 201
    assert rebook.json()["id"] != reservation["id"]
    assert client.get(f"/api/reservations/{reservation['id']}").json()["status"] == "cancelled"


def test_reservation_filters_both_statuses_and_sorting(client: TestClient) -> None:
    response = client.get("/api/reservations?date=2027-03-15&room_id=andes")
    filtered = response.json()["reservations"]
    assert len(filtered) == 3
    assert filtered[0]["id"] == "r-001"
    assert filtered[1]["id"] == "r-002"
    assert filtered[2]["id"] == "r-005"
    assert filtered[2]["status"] == "cancelled"
    complete = client.get("/api/reservations?date=2027-03-15").json()["reservations"]
    assert len(complete) == 8
    assert complete[0]["id"] == "r-001"
    assert complete[1]["id"] == "r-002"
    assert complete[2]["id"] == "r-005"
    assert complete[3]["id"] == "r-003"
    assert complete[4]["id"] == "r-006"
    assert complete[5]["id"] == "r-007"
    assert complete[6]["id"] == "r-008"
    assert complete[7]["id"] == "r-004"
    assert client.get("/api/reservations?date=2000-01-01").json() == {"reservations": []}


def test_maximal_free_intervals_and_fully_booked_day(client: TestClient) -> None:
    assert client.get("/api/rooms/andes/free-intervals?date=2027-03-15").json() == {
        "room_id": "andes",
        "date": "2027-03-15",
        "intervals": [
            {"start": "08:00", "end": "09:00"},
            {"start": "10:00", "end": "10:30"},
            {"start": "11:30", "end": "20:00"},
        ],
    }
    assert (
        client.get("/api/rooms/huascaran/free-intervals?date=2027-03-15").json()["intervals"] == []
    )
    assert client.get("/api/rooms/andes/free-intervals?date=2000-01-01").json()["intervals"] == [
        {"start": "08:00", "end": "20:00"}
    ]


@pytest.mark.parametrize(
    ("path", "code", "field"),
    [
        ("/api/rooms/missing", "room_not_found", None),
        ("/api/rooms/missing/free-intervals?date=2027-03-15", "room_not_found", None),
        ("/api/reservations?date=2027-03-15&room_id=missing", "room_not_found", "room_id"),
        ("/api/reservations/missing", "reservation_not_found", None),
    ],
)
def test_unknown_resources(client: TestClient, path: str, code: str, field: str | None) -> None:
    response = client.get(path)
    assert response.status_code == 404
    error = response.json()["error"]
    assert set(error) == {"code", "message", "field"}
    assert error["code"] == code
    assert error["field"] == field
    assert isinstance(error["message"], str)
    assert error["message"]


@pytest.mark.parametrize(
    ("patch", "status", "code", "field"),
    [
        ({"room_id": "missing"}, 404, "room_not_found", "room_id"),
        ({"attendees": 9}, 422, "capacity_exceeded", "attendees"),
        ({"start": "09:45"}, 409, "reservation_conflict", None),
        ({"start": "10:00", "end": "10:00"}, 422, "invalid_request", "end"),
        ({"start": "11:00", "end": "10:30"}, 422, "invalid_request", "end"),
        ({"start": "07:45"}, 422, "outside_opening_hours", "end"),
        ({"start": "16:15", "end": "20:15"}, 422, "outside_opening_hours", "end"),
        ({"start": "08:00", "end": "12:15"}, 422, "outside_opening_hours", "end"),
        ({"attendees": 0}, 422, "invalid_request", "attendees"),
        ({"attendees": True}, 422, "invalid_request", "attendees"),
        ({"attendees": "4"}, 422, "invalid_request", "attendees"),
        ({"attendees": 1.5}, 422, "invalid_request", "attendees"),
        ({"title": "  "}, 422, "invalid_request", "title"),
        ({"title": "x" * 121}, 422, "invalid_request", "title"),
        ({"title": None}, 422, "invalid_request", "title"),
        ({"date": "2027-02-29"}, 422, "invalid_request", "date"),
        ({"date": "2100-01-01"}, 422, "invalid_request", "date"),
        ({"start": "8:00"}, 422, "invalid_request", "start"),
        ({"end": "10:31"}, 422, "invalid_request", "end"),
        ({"status": "cancelled"}, 422, "invalid_request", "status"),
        ({"room_id": "missing", "title": ""}, 422, "invalid_request", "title"),
    ],
)
def test_booking_rejections_are_atomic(
    client: TestClient, patch: dict[str, object], status: int, code: str, field: str | None
) -> None:
    before = client.get("/api/reservations?date=2027-03-15").json()
    response = client.post("/api/reservations", json={**BOOKING, **patch})
    assert response.status_code == status
    assert response.json()["error"]["code"] == code
    assert response.json()["error"]["field"] == field
    assert client.get("/api/reservations?date=2027-03-15").json() == before


@pytest.mark.parametrize(
    ("patch", "field"),
    [
        ({"id": "a"}, "id"),
        ({"id": "a--b"}, "id"),
        ({"id": "-ab"}, "id"),
        ({"id": "ab-"}, "id"),
        ({"id": "ANDES"}, "id"),
        ({"id": "a" * 33}, "id"),
        ({"name": " "}, "name"),
        ({"name": "x" * 81}, "name"),
        ({"capacity": 0}, "capacity"),
        ({"capacity": 201}, "capacity"),
        ({"capacity": False}, "capacity"),
        ({"capacity": 1.0}, "capacity"),
        ({"unknown": 1}, "unknown"),
    ],
)
def test_invalid_rooms(client: TestClient, patch: dict[str, object], field: str) -> None:
    response = client.post(
        "/api/rooms", json={"id": "new-room", "name": "Room", "capacity": 1, **patch}
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_request"
    assert response.json()["error"]["field"] == field
    assert len(client.get("/api/rooms").json()["rooms"]) == 4
