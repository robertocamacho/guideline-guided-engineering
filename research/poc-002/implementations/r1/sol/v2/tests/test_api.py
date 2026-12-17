import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from typing import Any

import pytest
from fastapi.testclient import TestClient

from backend.app import create_app
from backend.storage import ROOT

DAY = "2027-03-15"
SEARCH: dict[str, str | int] = {"date": DAY, "start": "09:00", "end": "10:00", "attendees": 4}
BOOKING: dict[str, str | int] = {**SEARCH, "room_id": "titicaca", "title": "Team meeting"}
ROOM_KEYS = {"id", "name", "capacity"}
RESERVATION_KEYS = {"id", "room_id", "date", "start", "end", "title", "attendees", "status"}


def assert_error(response: Any, status: int, code: str, field: str | None) -> None:
    assert response.status_code == status, response.text
    assert response.headers["content-type"] == "application/json"
    assert set(response.json()) == {"error"}
    error = response.json()["error"]
    assert set(error) == {"code", "message", "field"}
    assert error["code"] == code
    assert error["field"] == field
    assert isinstance(error["message"], str) and error["message"].strip()


def test_seed_and_exact_shapes(client: TestClient) -> None:
    seed = json.loads((ROOT / "fixtures/seed.json").read_text())
    rooms = client.get("/api/rooms").json()["rooms"]
    assert rooms == sorted(seed["rooms"], key=lambda r: r["id"])
    assert all(set(room) == ROOM_KEYS for room in rooms)
    assert client.get("/api/rooms/andes").json() == rooms[0]
    expected = sorted(
        [r for r in seed["reservations"] if r["date"] == DAY],
        key=lambda r: (r["room_id"], r["start"], r["id"]),
    )
    assert client.get("/api/reservations", params={"date": DAY}).json() == {
        "reservations": expected
    }
    assert all(set(row) == RESERVATION_KEYS for row in expected)
    assert client.get("/api/reservations/r-001").json() == seed["reservations"][0]
    filtered = client.get("/api/reservations", params={"date": DAY, "room_id": "andes"}).json()
    assert all(row["room_id"] == "andes" for row in filtered["reservations"])
    assert client.get("/api/reservations?date=2000-01-01").json() == {"reservations": []}


def test_room_registration_trim_and_duplicate(client: TestClient) -> None:
    payload = {"id": "lima-2", "name": "  Lima  ", "capacity": 200}
    response = client.post("/api/rooms", json=payload)
    assert response.status_code == 201
    assert response.json() == {**payload, "name": "Lima"}
    assert client.get("/api/rooms/lima-2").json() == response.json()
    assert "lima-2" in [room["id"] for room in client.get("/api/rooms").json()["rooms"]]
    assert_error(client.post("/api/rooms", json=payload), 409, "room_exists", "id")


@pytest.mark.parametrize(
    "field,value",
    [
        ("id", "a"),
        ("id", "UPPER"),
        ("id", "-bad"),
        ("id", "bad-"),
        ("id", "two--hyphens"),
        ("id", "a" * 33),
        ("id", "with space"),
        ("name", "   "),
        ("name", "x" * 81),
        ("name", 123),
        ("capacity", 0),
        ("capacity", 201),
        ("capacity", True),
        ("capacity", 1.5),
        ("capacity", "8"),
        ("capacity", None),
        ("extra", "x"),
    ],
)
def test_bad_room_fields(client: TestClient, field: str, value: Any) -> None:
    payload = {"id": "new-room", "name": "New", "capacity": 8, field: value}
    assert_error(client.post("/api/rooms", json=payload), 422, "invalid_request", field)
    assert len(client.get("/api/rooms").json()["rooms"]) == 4


@pytest.mark.parametrize("field", ["id", "name", "capacity"])
def test_missing_room_fields(client: TestClient, field: str) -> None:
    payload: dict[str, Any] = {"id": "new-room", "name": "New", "capacity": 8}
    del payload[field]
    assert_error(client.post("/api/rooms", json=payload), 422, "invalid_request", field)


def test_availability_half_open_and_capacity(client: TestClient) -> None:
    response = client.get("/api/availability", params=SEARCH)
    assert response.status_code == 200
    assert set(response.json()) == {"date", "start", "end", "attendees", "rooms"}
    assert {k: v for k, v in response.json().items() if k != "rooms"} == SEARCH
    assert [room["id"] for room in response.json()["rooms"]] == ["titicaca"]
    adjacent: dict[str, str | int] = {**SEARCH, "start": "10:00", "end": "10:30", "attendees": 8}
    assert [r["id"] for r in client.get("/api/availability", params=adjacent).json()["rooms"]] == [
        "andes",
        "titicaca",
    ]
    cancelled: dict[str, str | int] = {**SEARCH, "start": "13:00", "end": "14:00", "attendees": 8}
    assert [r["id"] for r in client.get("/api/availability", params=cancelled).json()["rooms"]] == [
        "andes",
        "titicaca",
    ]
    assert (
        client.get("/api/availability", params={**SEARCH, "attendees": 201}).json()["rooms"] == []
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("date", "2027-02-29"),
        ("date", "1999-12-31"),
        ("date", "2100-01-01"),
        ("date", "2027-3-15"),
        ("date", "2027-13-01"),
        ("date", ""),
        ("start", "9:00"),
        ("start", "24:00"),
        ("start", "09:05"),
        ("end", "10:00:00"),
        ("end", "09:00"),
        ("end", "08:00"),
        ("attendees", "1.5"),
        ("attendees", "true"),
        ("attendees", "-1"),
        ("attendees", "0"),
        ("attendees", ""),
        ("attendees", "1e2"),
        ("extra", "x"),
    ],
)
def test_bad_search(client: TestClient, field: str, value: str) -> None:
    assert_error(
        client.get("/api/availability", params={**SEARCH, field: value}),
        422,
        "invalid_request",
        field,
    )


@pytest.mark.parametrize("field", list(SEARCH))
def test_missing_search(client: TestClient, field: str) -> None:
    params = {key: value for key, value in SEARCH.items() if key != field}
    assert_error(client.get("/api/availability", params=params), 422, "invalid_request", field)


@pytest.mark.parametrize("start,end", [("05:45", "06:00"), ("21:45", "22:15"), ("08:00", "12:15")])
def test_opening_and_duration(client: TestClient, start: str, end: str) -> None:
    params = {**SEARCH, "start": start, "end": end}
    assert_error(
        client.get("/api/availability", params=params), 422, "outside_opening_hours", "end"
    )
    assert_error(
        client.post("/api/reservations", json={**BOOKING, **params}),
        422,
        "outside_opening_hours",
        "end",
    )


def test_free_intervals_maximal(client: TestClient) -> None:
    assert client.get(f"/api/rooms/andes/free-intervals?date={DAY}").json() == {
        "room_id": "andes",
        "date": DAY,
        "intervals": [
            {"start": "08:00", "end": "09:00"},
            {"start": "10:00", "end": "10:30"},
            {"start": "11:30", "end": "20:00"},
        ],
    }
    assert client.get(f"/api/rooms/huascaran/free-intervals?date={DAY}").json()["intervals"] == []
    assert client.get("/api/rooms/andes/free-intervals?date=2000-01-01").json()["intervals"] == [
        {"start": "08:00", "end": "20:00"}
    ]
    client.post("/api/reservations/r-007/cancel")
    assert client.get(f"/api/rooms/huascaran/free-intervals?date={DAY}").json()["intervals"] == [
        {"start": "12:00", "end": "16:00"}
    ]


def test_booking_cancel_and_reuse_time(client: TestClient) -> None:
    payload = {**BOOKING, "title": "  Team meeting  "}
    response = client.post("/api/reservations", json=payload)
    assert response.status_code == 201
    booking = response.json()
    assert set(booking) == RESERVATION_KEYS
    assert booking == {**BOOKING, "id": booking["id"], "status": "active"}
    assert client.get(f"/api/reservations/{booking['id']}").json() == booking
    assert_error(client.post("/api/reservations", json=BOOKING), 409, "reservation_conflict", None)
    cancel_path = f"/api/reservations/{booking['id']}/cancel"
    cancelled = client.post(cancel_path).json()
    assert cancelled == {**booking, "status": "cancelled"}
    assert client.post(cancel_path, json={}).json() == cancelled
    replacement = client.post("/api/reservations", json=BOOKING)
    assert replacement.status_code == 201
    assert replacement.json()["id"] != booking["id"]


@pytest.mark.parametrize("start,end", [("08:00", "08:15"), ("16:00", "20:00"), ("10:00", "10:30")])
def test_valid_boundaries(client: TestClient, start: str, end: str) -> None:
    assert (
        client.post(
            "/api/reservations", json={**BOOKING, "room_id": "andes", "start": start, "end": end}
        ).status_code
        == 201
    )


def test_book_seed_gap_between_adjacent_reservations(client: TestClient) -> None:
    payload = {
        **BOOKING,
        "room_id": "andes",
        "start": "10:00",
        "end": "10:30",
        "title": "Client call",
    }
    path = f"/api/reservations?date={DAY}&room_id=andes"
    before = client.get(path).json()["reservations"]
    search = {key: payload[key] for key in SEARCH}
    available = client.get("/api/availability", params=search).json()["rooms"]
    assert "andes" in [room["id"] for room in available]

    response = client.post("/api/reservations", json=payload)
    assert response.status_code == 201, response.text
    booking = response.json()
    assert booking == {**payload, "id": booking["id"], "status": "active"}
    assert client.get(f"/api/reservations/{booking['id']}").json() == booking
    assert client.get(path).json()["reservations"] == [before[0], booking, *before[1:]]
    assert client.get(f"/api/rooms/andes/free-intervals?date={DAY}").json()["intervals"] == [
        {"start": "08:00", "end": "09:00"},
        {"start": "11:30", "end": "20:00"},
    ]
    assert_error(client.post("/api/reservations", json=payload), 409, "reservation_conflict", None)


@pytest.mark.parametrize(
    "start,end", [("08:30", "09:15"), ("09:15", "09:45"), ("09:45", "10:15"), ("08:30", "10:15")]
)
def test_overlap_shapes(client: TestClient, start: str, end: str) -> None:
    assert_error(
        client.post(
            "/api/reservations", json={**BOOKING, "room_id": "andes", "start": start, "end": end}
        ),
        409,
        "reservation_conflict",
        None,
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("attendees", 13),
        ("attendees", True),
        ("attendees", 1.0),
        ("attendees", "4"),
        ("attendees", 0),
        ("title", " "),
        ("title", "x" * 121),
        ("title", None),
        ("room_id", ""),
        ("extra", "value"),
        ("date", "2027-02-29"),
        ("start", "09:01"),
    ],
)
def test_bad_booking_fields(client: TestClient, field: str, value: Any) -> None:
    code = (
        "capacity_exceeded"
        if field == "attendees" and type(value) is int and value == 13
        else "invalid_request"
    )
    assert_error(client.post("/api/reservations", json={**BOOKING, field: value}), 422, code, field)


@pytest.mark.parametrize("field", list(BOOKING))
def test_missing_booking_fields(client: TestClient, field: str) -> None:
    payload = {key: value for key, value in BOOKING.items() if key != field}
    assert_error(client.post("/api/reservations", json=payload), 422, "invalid_request", field)


@pytest.mark.parametrize(
    "method,path,body,field",
    [
        ("get", "/api/rooms/missing", None, None),
        ("get", "/api/rooms/missing/free-intervals?date=2027-03-15", None, None),
        ("get", "/api/reservations?date=2027-03-15&room_id=missing", None, "room_id"),
        ("post", "/api/reservations", {**BOOKING, "room_id": "missing"}, "room_id"),
    ],
)
def test_unknown_rooms(
    client: TestClient, method: str, path: str, body: Any, field: str | None
) -> None:
    assert_error(client.request(method, path, json=body), 404, "room_not_found", field)


def test_unknown_reservations(client: TestClient) -> None:
    assert_error(client.get("/api/reservations/missing"), 404, "reservation_not_found", None)
    assert_error(
        client.post("/api/reservations/missing/cancel"), 404, "reservation_not_found", None
    )


@pytest.mark.parametrize(
    "raw,field",
    [
        ("{", None),
        ("null", None),
        ("[]", None),
        ('"body"', None),
        ("", None),
        ('{"id":"one","id":"two"}', "id"),
        ('{"capacity":NaN}', None),
        ('{"capacity":Infinity}', None),
    ],
)
def test_malformed_bodies(client: TestClient, raw: str, field: str | None) -> None:
    assert_error(
        client.post("/api/rooms", content=raw, headers={"Content-Type": "application/json"}),
        422,
        "invalid_request",
        field,
    )


def test_repeated_unknown_empty_and_validation_precedence(client: TestClient) -> None:
    assert_error(
        client.get(
            "/api/availability?date=2027-03-15&date=2027-03-16&start=09:00&end=10:00&attendees=4"
        ),
        422,
        "invalid_request",
        "date",
    )
    assert_error(client.get("/api/rooms?extra=x"), 422, "invalid_request", "extra")
    assert_error(client.get("/api/rooms/andes?extra=x"), 422, "invalid_request", "extra")
    assert_error(client.get("/api/reservations/r-001?extra=x"), 422, "invalid_request", "extra")
    assert_error(client.get("/api/reservations?date="), 422, "invalid_request", "date")
    assert_error(
        client.get("/api/rooms/missing/free-intervals?date=bad"), 422, "invalid_request", "date"
    )
    assert_error(
        client.post("/api/reservations/missing/cancel", json={"extra": 1}),
        422,
        "invalid_request",
        "extra",
    )
    assert_error(client.post("/api/rooms?extra=x", json={}), 422, "invalid_request", "extra")
    assert_error(client.post("/api/rooms", content="{}"), 422, "invalid_request", None)
    assert_error(
        client.post("/api/reservations", json={**BOOKING, "start": "07:00", "extra": 1}),
        422,
        "invalid_request",
        "extra",
    )
    assert_error(
        client.post("/api/reservations", json={**BOOKING, "room_id": "missing", "title": ""}),
        422,
        "invalid_request",
        "title",
    )
    assert_error(client.get("/api/no-such-endpoint"), 404, "invalid_request", None)
    assert_error(client.delete("/api/rooms/andes"), 405, "invalid_request", None)


def test_persistence_read_only_and_reset(tmp_path: Path) -> None:
    directory = tmp_path / "office"
    with TestClient(create_app(directory)) as first:
        created = first.post("/api/reservations", json=BOOKING).json()
        first.post("/api/reservations/r-001/cancel")
        first.post("/api/rooms", json={"id": "new", "name": "New", "capacity": 10})
    database = directory / "reservations.sqlite3"
    before = hashlib.sha256(database.read_bytes()).hexdigest()
    with TestClient(create_app(directory)) as second:
        assert second.get(f"/api/reservations/{created['id']}").json() == created
        assert second.get("/api/reservations/r-001").json()["status"] == "cancelled"
        assert second.get("/api/rooms/new").status_code == 200
        second.get("/api/availability", params=SEARCH)
        second.get(f"/api/rooms/andes/free-intervals?date={DAY}")
        second.get("/api/reservations", params={"date": DAY})
        assert hashlib.sha256(database.read_bytes()).hexdigest() == before
        second.post(f"/api/reservations/{created['id']}/cancel")
    with TestClient(create_app(directory)) as third:
        replacement = third.post("/api/reservations", json=BOOKING).json()
        assert replacement["id"] != created["id"]
    database.unlink()
    with TestClient(create_app(directory)) as reset:
        assert len(reset.get("/api/rooms").json()["rooms"]) == 4
        assert reset.get("/api/reservations/r-001").json()["status"] == "active"
        assert reset.get(f"/api/reservations/{created['id']}").status_code == 404


def test_concurrent_booking_only_one_succeeds(tmp_path: Path) -> None:
    apps = [create_app(tmp_path), create_app(tmp_path)]
    barrier = Barrier(2)

    def reserve(index: int) -> int:
        with TestClient(apps[index]) as client:
            barrier.wait(timeout=5)
            return client.post("/api/reservations", json=BOOKING).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(reserve, [0, 1]))
    assert sorted(statuses) == [201, 409]


def test_real_calendar_boundaries(client: TestClient) -> None:
    for day in ["2000-02-29", "2099-12-31", "2028-02-29", "2027-03-14"]:
        response = client.post(
            "/api/reservations", json={**BOOKING, "room_id": "andes", "date": day}
        )
        assert response.status_code == 201
    assert len(client.get("/api/reservations?date=2000-02-29").json()["reservations"]) == 1


def test_large_attendee_count(client: TestClient) -> None:
    count = 10**50
    assert (
        client.get("/api/availability", params={**SEARCH, "attendees": count}).json()["rooms"] == []
    )
    assert_error(
        client.post("/api/reservations", json={**BOOKING, "attendees": count}),
        422,
        "capacity_exceeded",
        "attendees",
    )


def test_rejected_mutations_leave_database_unchanged(client: TestClient, tmp_path: Path) -> None:
    database = tmp_path / "reservations.sqlite3"
    before = database.read_bytes()
    assert client.post("/api/reservations", json={**BOOKING, "room_id": "andes"}).status_code == 409
    assert client.post("/api/reservations", json={**BOOKING, "attendees": 13}).status_code == 422
    assert client.post("/api/reservations", json={**BOOKING, "title": ""}).status_code == 422
    assert (
        client.post(
            "/api/rooms", json={"id": "andes", "name": "Duplicate", "capacity": 8}
        ).status_code
        == 409
    )
    assert client.post("/api/reservations/missing/cancel").status_code == 404
    assert database.read_bytes() == before
