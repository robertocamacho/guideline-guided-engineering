"""T2 malformed boundaries, rule combinations and HTTP isolation."""

import pytest
from fastapi.testclient import TestClient


@pytest.mark.parametrize(
    ("query", "field"),
    [
        ("", "date"),
        ("date=", "date"),
        ("date=2027-03-15&start=08:00&end=08:15", "attendees"),
        ("date=2027-03-15&start=08:00&end=08:15&attendees=1&attendees=2", "attendees"),
        ("date=2027-03-15&start=08:00&end=08:15&attendees=1&extra=x", "extra"),
        ("date=2027-03-15&start=08:00&end=08:15&attendees=1.0", "attendees"),
        ("date=2027-03-15&start=08:00&end=08:15&attendees=-1", "attendees"),
        ("date=2027-03-15&start=08:00&end=08:15&attendees=0", "attendees"),
        ("date=2027-03-15&start=08:00&end=08:15&attendees=true", "attendees"),
        ("date=2027-03-15&start=08:00&end=08:15&attendees=", "attendees"),
        ("date=2027-3-15&start=08:00&end=08:15&attendees=1", "date"),
        ("date=1999-12-31&start=08:00&end=08:15&attendees=1", "date"),
        ("date=2028-02-30&start=08:00&end=08:15&attendees=1", "date"),
        ("date=2027-03-15&start=24:00&end=08:15&attendees=1", "start"),
        ("date=2027-03-15&start=08:01&end=08:15&attendees=1", "start"),
        ("date=2027-03-15&start=08:00&end=08:15&attendees=1&date=2027-03-15", "date"),
    ],
)
def test_query_rejects_missing_unknown_repeated_and_malformed(
    client: TestClient, query: str, field: str
) -> None:
    response = client.get(f"/api/availability?{query}")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_request"
    assert response.json()["error"]["field"] == field


@pytest.mark.parametrize(
    ("raw", "field"),
    [
        ('{"id":', None),
        ("[]", None),
        ("null", None),
        ("true", None),
        ("", None),
        ('{"id":"first","id":"second","name":"Room","capacity":1}', "id"),
        ('{"name":"Room","capacity":1}', "id"),
        ('{"id":"ab","name":"Room","capacity":null}', "capacity"),
    ],
)
def test_strict_json_body(client: TestClient, raw: str, field: str | None) -> None:
    response = client.post("/api/rooms", content=raw, headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_request"
    assert response.json()["error"]["field"] == field
    assert len(client.get("/api/rooms").json()["rooms"]) == 4


def test_wrong_content_type_and_cancellation_body_preserve_state(client: TestClient) -> None:
    response = client.post("/api/rooms", content='{"id":"ab","name":"R","capacity":1}')
    assert response.status_code == 422
    assert response.json()["error"]["field"] is None
    rejected = client.post("/api/reservations/r-001/cancel", json={"status": "cancelled"})
    assert rejected.status_code == 422
    assert rejected.json()["error"]["field"] == "status"
    assert client.get("/api/reservations/r-001").json()["status"] == "active"
    assert client.post("/api/reservations/missing/cancel").status_code == 404


@pytest.mark.parametrize(
    "path",
    [
        "/api/rooms?extra=1",
        "/api/rooms/andes?extra=1",
        "/api/reservations/r-001?extra=1",
        "/api/reservations?date=2027-03-15&room_id=",
        "/api/reservations",
        "/api/rooms/andes/free-intervals",
        "/api/rooms/andes/free-intervals?date=2027-03-15&date=2027-03-15",
    ],
)
def test_query_contract_on_other_endpoints(client: TestClient, path: str) -> None:
    assert client.get(path).status_code == 422


@pytest.mark.parametrize(
    "headers",
    [
        {"Origin": "https://foreign.example"},
        {"Origin": "null"},
        {"Sec-Fetch-Site": "cross-site"},
        {"Origin": "http://testserver", "Sec-Fetch-Site": "cross-site"},
    ],
)
def test_foreign_origin_cannot_cancel(client: TestClient, headers: dict[str, str]) -> None:
    response = client.post("/api/reservations/r-001/cancel", headers=headers)
    assert response.status_code == 403
    assert response.json() == {
        "error": {
            "code": "origin_not_allowed",
            "message": "Cross-origin changes are not allowed.",
            "field": None,
        }
    }
    assert client.get("/api/reservations/r-001").json()["status"] == "active"
    assert "access-control-allow-origin" not in response.headers


def test_same_origin_and_http_errors(client: TestClient) -> None:
    assert (
        client.post(
            "/api/reservations/r-001/cancel", headers={"Origin": "http://testserver"}
        ).status_code
        == 200
    )
    response = client.delete("/api/rooms/andes")
    assert response.status_code == 405
    assert response.json()["error"]["code"] == "http_error"
    assert client.get("/api/missing").json()["error"]["code"] == "http_error"


def test_attendees_has_no_artificial_capacity_ceiling(client: TestClient) -> None:
    response = client.get(
        "/api/availability",
        params={
            "date": "2027-03-15",
            "start": "08:00",
            "end": "08:15",
            "attendees": "1" + "0" * 100,
        },
    )
    assert response.status_code == 200
    assert response.json()["attendees"] == 10**100
    assert response.json()["rooms"] == []


def test_parser_range_failure_is_a_controlled_invalid_request(client: TestClient) -> None:
    response = client.get(
        "/api/availability",
        params={
            "date": "2027-03-15",
            "start": "08:00",
            "end": "08:15",
            "attendees": "1" + "0" * 4300,
        },
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_request"
    assert response.json()["error"]["field"] == "attendees"


@pytest.mark.parametrize(
    ("date", "start", "end"),
    [
        ("2000-01-01", "08:00", "08:15"),
        ("2099-12-31", "19:45", "20:00"),
        ("2028-02-29", "08:00", "12:00"),
        ("2027-03-20", "16:00", "20:00"),
    ],
)
def test_date_hours_duration_and_weekend_boundaries(
    client: TestClient, date: str, start: str, end: str
) -> None:
    response = client.post(
        "/api/reservations",
        json={
            "room_id": "andes",
            "date": date,
            "start": start,
            "end": end,
            "title": "x" * 120,
            "attendees": 1,
        },
    )
    assert response.status_code == 201
    assert response.json()["date"] == date
    assert response.json()["title"] == "x" * 120


def test_cancelled_reservation_does_not_block_and_other_rooms_and_dates_are_isolated(
    client: TestClient,
) -> None:
    cancelled_time = client.post(
        "/api/reservations",
        json={
            "room_id": "andes",
            "date": "2027-03-15",
            "start": "13:00",
            "end": "14:00",
            "title": "Reuse",
            "attendees": 8,
        },
    )
    assert cancelled_time.status_code == 201
    other_room = client.post(
        "/api/reservations",
        json={
            "room_id": "titicaca",
            "date": "2027-03-15",
            "start": "09:00",
            "end": "10:00",
            "title": "Other room",
            "attendees": 1,
        },
    )
    assert other_room.status_code == 201
    other_date = client.post(
        "/api/reservations",
        json={
            "room_id": "andes",
            "date": "2027-03-16",
            "start": "09:00",
            "end": "10:00",
            "title": "Other date",
            "attendees": 1,
        },
    )
    assert other_date.status_code == 201


@pytest.mark.parametrize(
    ("start", "end"),
    [
        ("08:45", "09:15"),
        ("09:15", "09:45"),
        ("08:45", "10:15"),
        ("09:45", "10:15"),
    ],
)
def test_all_half_open_overlap_shapes(client: TestClient, start: str, end: str) -> None:
    response = client.post(
        "/api/reservations",
        json={
            "room_id": "andes",
            "date": "2027-03-15",
            "start": start,
            "end": end,
            "title": "Conflict",
            "attendees": 1,
        },
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "reservation_conflict"
