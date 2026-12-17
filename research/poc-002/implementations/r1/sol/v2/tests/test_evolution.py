"""Public API coverage for effective openings and atomic reservation changes."""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from typing import Any

import pytest
from fastapi.testclient import TestClient
from test_api import BOOKING, DAY, SEARCH, assert_error

from backend.app import create_app
from backend.schedules import WEEKDAYS, default_weekly
from backend.storage import ROOT


def interval(start: str, end: str) -> dict[str, str]:
    return {"start": start, "end": end}


def free(client: TestClient, room: str, day: str) -> list[dict[str, str]]:
    response = client.get(f"/api/rooms/{room}/free-intervals", params={"date": day})
    assert response.status_code == 200
    return response.json()["intervals"]


def test_seed_schedules_exceptions_and_default(client: TestClient) -> None:
    seed = json.loads((ROOT / "fixtures/seed.json").read_text())
    for room in seed["rooms"]:
        room_id = room["id"]
        assert client.get(f"/api/rooms/{room_id}/schedule").json() == {
            "room_id": room_id,
            "weekly": seed["schedules"].get(room_id, default_weekly()),
        }
        assert client.get(f"/api/rooms/{room_id}/exceptions").json() == {
            "room_id": room_id,
            "exceptions": seed["exceptions"].get(room_id, []),
        }
    client.post("/api/rooms", json={"id": "new-room", "name": "New", "capacity": 4})
    assert client.get("/api/rooms/new-room/schedule").json()["weekly"] == default_weekly()
    assert free(client, "andes", "2027-03-17") == []
    assert free(client, "atacama", "2027-03-20") == []
    assert free(client, "titicaca", "2027-03-19") == [interval("10:00", "15:00")]
    assert free(client, "titicaca", "2027-03-16") == [
        interval("07:00", "12:00"),
        interval("13:00", "19:00"),
    ]
    assert free(client, "titicaca", DAY) == [
        interval("07:00", "12:00"),
        interval("13:00", "14:00"),
        interval("16:00", "19:00"),
    ]


@pytest.mark.parametrize(
    "openings",
    [
        None,
        {},
        "08:00-12:00",
        [None],
        [{"start": "08:00"}],
        [{"start": "08:00", "end": "12:00", "extra": 1}],
        [interval("8:00", "12:00")],
        [interval("08:05", "12:00")],
        [interval("05:45", "12:00")],
        [interval("20:00", "22:15")],
        [interval("12:00", "12:00")],
        [interval("13:00", "12:00")],
        [interval("10:00", "12:00"), interval("08:00", "09:00")],
        [interval("08:00", "12:00"), interval("11:45", "13:00")],
        [{"start": 8, "end": "12:00"}],
        [interval("24:00", "25:00")],
    ],
)
def test_invalid_intervals_in_both_bodies(client: TestClient, openings: Any) -> None:
    assert_error(
        client.put(
            "/api/rooms/andes/schedule", json={"weekly": {**default_weekly(), "monday": openings}}
        ),
        422,
        "invalid_request",
        "weekly",
    )
    assert_error(
        client.put("/api/rooms/andes/exceptions/2027-04-01", json={"intervals": openings}),
        422,
        "invalid_request",
        "intervals",
    )
    assert client.get("/api/rooms/andes/schedule").json()["weekly"] == default_weekly()
    assert len(client.get("/api/rooms/andes/exceptions").json()["exceptions"]) == 1


@pytest.mark.parametrize(
    "weekly",
    [
        None,
        [],
        {},
        {"Monday": []},
        {day: [] for day in WEEKDAYS[:-1]},
        {**default_weekly(), "extra": []},
    ],
)
def test_invalid_weekly_shape(client: TestClient, weekly: Any) -> None:
    assert_error(
        client.put("/api/rooms/andes/schedule", json={"weekly": weekly}),
        422,
        "invalid_request",
        "weekly",
    )


def test_new_endpoint_validation(client: TestClient) -> None:
    assert_error(client.put("/api/rooms/andes/schedule", json={}), 422, "invalid_request", "weekly")
    assert_error(
        client.put("/api/rooms/andes/schedule", json={"weekly": default_weekly(), "extra": 1}),
        422,
        "invalid_request",
        "extra",
    )
    assert_error(
        client.put("/api/rooms/andes/exceptions/2027-04-01", json={}),
        422,
        "invalid_request",
        "intervals",
    )
    for day in ["2027-02-29", "1999-01-01", "2100-01-01", "2027-4-01", "bad"]:
        assert_error(
            client.put(f"/api/rooms/andes/exceptions/{day}", json={"intervals": []}),
            422,
            "invalid_request",
            "date",
        )
        assert_error(
            client.delete(f"/api/rooms/andes/exceptions/{day}"), 422, "invalid_request", "date"
        )
    for endpoint in ["schedule", "exceptions"]:
        assert_error(
            client.get(f"/api/rooms/andes/{endpoint}?extra=1"), 422, "invalid_request", "extra"
        )
        assert_error(client.get(f"/api/rooms/missing/{endpoint}"), 404, "room_not_found", None)
    assert_error(
        client.put("/api/rooms/missing/schedule", json={"weekly": default_weekly()}),
        404,
        "room_not_found",
        None,
    )
    assert_error(
        client.put("/api/rooms/missing/exceptions/2027-04-01", json={"intervals": []}),
        404,
        "room_not_found",
        None,
    )
    assert_error(
        client.delete("/api/rooms/missing/exceptions/2027-04-01"), 404, "room_not_found", None
    )
    for endpoint, raw, field in [
        ("schedule", '{"weekly":{"monday":[],"monday":[]}}', "weekly"),
        (
            "exceptions/2027-04-01",
            '{"intervals":[{"start":"08:00","start":"09:00","end":"10:00"}]}',
            "intervals",
        ),
    ]:
        assert_error(
            client.put(
                f"/api/rooms/andes/{endpoint}",
                content=raw,
                headers={"Content-Type": "application/json"},
            ),
            422,
            "invalid_request",
            field,
        )


def test_opening_changes_rollback_and_cancelled_ignored(client: TestClient) -> None:
    path = "/api/rooms/andes/schedule"
    initial = client.get(path).json()
    weekly = {**default_weekly(), "monday": [interval("10:00", "20:00")]}
    assert_error(client.put(path, json={"weekly": weekly}), 409, "opening_conflict", None)
    assert client.get(path).json() == initial
    exception = f"/api/rooms/andes/exceptions/{DAY}"
    assert_error(client.put(exception, json={"intervals": []}), 409, "opening_conflict", None)
    assert client.get("/api/rooms/andes/exceptions").json()["exceptions"] == [
        {"date": "2027-03-17", "intervals": []}
    ]
    client.post("/api/reservations/r-001/cancel")
    assert client.put(path, json={"weekly": weekly}).status_code == 200
    # Shrinking hours ignores the cancelled retrospective at 13:00.
    weekly["monday"] = [interval("10:00", "12:00")]
    assert client.put(path, json={"weekly": weekly}).json() == {
        "room_id": "andes",
        "weekly": weekly,
    }
    assert (
        client.put(exception, json={"intervals": [interval("10:30", "11:30")]}).status_code == 200
    )
    assert free(client, "andes", DAY) == []


def test_exception_override_replacement_deletion_and_conflict(client: TestClient) -> None:
    path = "/api/rooms/andes/exceptions/2027-03-21"
    openings = [interval("06:00", "10:00"), interval("18:00", "22:00")]
    assert client.put(path, json={"intervals": openings}).json() == {
        "date": "2027-03-21",
        "intervals": openings,
    }
    created = client.post(
        "/api/reservations",
        json={
            **BOOKING,
            "room_id": "andes",
            "date": "2027-03-21",
            "start": "06:00",
            "end": "10:00",
        },
    )
    assert created.status_code == 201
    before = client.get("/api/rooms/andes/exceptions").json()
    assert_error(client.put(path, json={"intervals": []}), 409, "opening_conflict", None)
    assert_error(client.delete(path), 409, "opening_conflict", None)
    assert client.get("/api/rooms/andes/exceptions").json() == before
    # Weekly closure is allowed where an exception still covers the meeting.
    assert (
        client.put(
            "/api/rooms/andes/schedule", json={"weekly": {**default_weekly(), "sunday": []}}
        ).status_code
        == 200
    )
    client.post(f"/api/reservations/{created.json()['id']}/cancel")
    assert client.put(path, json={"intervals": []}).status_code == 200
    response = client.delete(path)
    assert response.status_code == 204 and response.content == b""
    assert free(client, "andes", "2027-03-21") == []
    assert_error(client.delete(path), 404, "exception_not_found", None)
    dates = [
        item["date"] for item in client.get("/api/rooms/andes/exceptions").json()["exceptions"]
    ]
    assert dates == sorted(dates)


def test_effective_availability_and_touching_hours(client: TestClient) -> None:
    early = {**SEARCH, "start": "07:00", "end": "08:00"}
    assert [r["id"] for r in client.get("/api/availability", params=early).json()["rooms"]] == [
        "titicaca"
    ]
    gap = {**SEARCH, "start": "11:00", "end": "13:15"}
    assert [r["id"] for r in client.get("/api/availability", params=gap).json()["rooms"]] == [
        "atacama"
    ]
    assert_error(
        client.post("/api/reservations", json={**BOOKING, **gap}),
        422,
        "outside_opening_hours",
        "end",
    )
    assert_error(
        client.post(
            "/api/reservations", json={**BOOKING, "room_id": "atacama", "date": "2027-03-20"}
        ),
        422,
        "outside_opening_hours",
        "end",
    )
    assert_error(
        client.post(
            "/api/reservations", json={**BOOKING, "room_id": "andes", "date": "2027-03-17"}
        ),
        422,
        "outside_opening_hours",
        "end",
    )
    # Touching exception intervals remain intact in the API, but act as one opening.
    created = client.post(
        "/api/reservations",
        json={**BOOKING, "date": "2027-03-19", "start": "11:00", "end": "14:00"},
    )
    assert created.status_code == 201
    assert free(client, "titicaca", "2027-03-19") == [
        interval("10:00", "11:00"),
        interval("14:00", "15:00"),
    ]
    client.post(f"/api/reservations/{created.json()['id']}/cancel")
    assert free(client, "titicaca", "2027-03-19") == [interval("10:00", "15:00")]
    weekly = {
        **default_weekly(),
        "tuesday": [interval("06:00", "08:00"), interval("08:00", "22:00")],
    }
    assert (
        client.put("/api/rooms/andes/schedule", json={"weekly": weekly}).json()["weekly"] == weekly
    )
    assert free(client, "andes", "2027-03-16") == [interval("06:00", "22:00")]
    assert (
        client.post(
            "/api/reservations",
            json={
                **BOOKING,
                "room_id": "andes",
                "date": "2027-03-16",
                "start": "07:00",
                "end": "09:00",
            },
        ).status_code
        == 201
    )
    assert (
        client.post(
            "/api/reservations",
            json={
                **BOOKING,
                "room_id": "andes",
                "date": "2027-03-16",
                "start": "21:45",
                "end": "22:00",
            },
        ).status_code
        == 201
    )


@pytest.mark.parametrize("start,end", [("08:30", "09:00"), ("10:00", "10:30"), ("11:30", "12:00")])
def test_reschedule_adjacent_to_seed_reservations(client: TestClient, start: str, end: str) -> None:
    created = client.post("/api/reservations", json=BOOKING)
    assert created.status_code == 201
    original = created.json()
    patch = {"room_id": "andes", "start": start, "end": end}
    path = f"/api/reservations/{original['id']}"
    response = client.patch(path, json=patch)
    assert response.status_code == 200, response.text
    assert response.json() == {**original, **patch}
    assert client.get(path).json() == response.json()


def test_reschedule_partial_self_overlap_and_released_time(client: TestClient) -> None:
    path = "/api/reservations/r-001"
    original = client.get(path).json()
    assert client.patch(path, json={"start": "09:15"}).json() == {**original, "start": "09:15"}
    assert (
        client.post(
            "/api/reservations", json={**BOOKING, "room_id": "andes", "end": "09:15"}
        ).status_code
        == 201
    )
    updated = client.patch(
        path,
        json={
            "room_id": "titicaca",
            "date": "2027-03-16",
            "start": "07:00",
            "end": "08:00",
            "attendees": 12,
        },
    )
    assert updated.status_code == 200
    assert updated.json() == {
        **original,
        "room_id": "titicaca",
        "date": "2027-03-16",
        "start": "07:00",
        "end": "08:00",
        "attendees": 12,
    }
    assert client.patch(path, json={"attendees": 12}).json() == updated.json()
    assert free(client, "titicaca", "2027-03-16")[0] == interval("08:00", "12:00")


@pytest.mark.parametrize(
    "patch,status,code,field",
    [
        ({}, 422, "invalid_request", None),
        ({"title": "Changed"}, 422, "invalid_request", "title"),
        ({"id": "changed"}, 422, "invalid_request", "id"),
        ({"status": "cancelled"}, 422, "invalid_request", "status"),
        ({"room_id": "bad--id"}, 422, "invalid_request", "room_id"),
        ({"room_id": None}, 422, "invalid_request", "room_id"),
        ({"date": "2027-02-29"}, 422, "invalid_request", "date"),
        ({"date": None}, 422, "invalid_request", "date"),
        ({"start": "09:01"}, 422, "invalid_request", "start"),
        ({"start": "10:00"}, 422, "invalid_request", "end"),
        ({"end": "08:00"}, 422, "invalid_request", "end"),
        ({"end": None}, 422, "invalid_request", "end"),
        ({"attendees": True}, 422, "invalid_request", "attendees"),
        ({"attendees": "4"}, 422, "invalid_request", "attendees"),
        ({"attendees": 0}, 422, "invalid_request", "attendees"),
        ({"attendees": None}, 422, "invalid_request", "attendees"),
        ({"attendees": 9}, 422, "capacity_exceeded", "attendees"),
        ({"start": "06:00", "end": "07:00"}, 422, "outside_opening_hours", "end"),
        ({"start": "08:00", "end": "12:15"}, 422, "outside_opening_hours", "end"),
        ({"date": "2027-03-17"}, 422, "outside_opening_hours", "end"),
        ({"room_id": "missing"}, 404, "room_not_found", "room_id"),
        ({"start": "10:30", "end": "11:30"}, 409, "reservation_conflict", None),
    ],
)
def test_reschedule_rejected_unchanged(
    client: TestClient, patch: Any, status: int, code: str, field: str | None
) -> None:
    path = "/api/reservations/r-001"
    original = client.get(path).json()
    assert_error(client.patch(path, json=patch), status, code, field)
    assert client.get(path).json() == original


def test_cancelled_reschedule_and_validation_priority(client: TestClient) -> None:
    assert_error(
        client.patch("/api/reservations/r-005", json={"start": "13:15"}),
        409,
        "reservation_cancelled",
        None,
    )
    assert_error(
        client.patch("/api/reservations/r-005", json={"start": "bad"}),
        422,
        "invalid_request",
        "start",
    )
    assert_error(
        client.patch("/api/reservations/r-005", json={"start": "15:00"}),
        422,
        "invalid_request",
        "end",
    )
    assert_error(
        client.patch("/api/reservations/missing", json={"start": "13:15"}),
        404,
        "reservation_not_found",
        None,
    )
    assert_error(
        client.patch("/api/reservations/missing", json={"start": None}),
        422,
        "invalid_request",
        "start",
    )


def test_evolution_persistence_and_reads_do_not_write(tmp_path: Path) -> None:
    with TestClient(create_app(tmp_path)) as client:
        weekly = {**default_weekly(), "sunday": []}
        client.put("/api/rooms/andes/schedule", json={"weekly": weekly})
        client.put(
            "/api/rooms/andes/exceptions/2027-04-01",
            json={"intervals": [interval("06:00", "22:00")]},
        )
        updated = client.patch(
            "/api/reservations/r-001", json={"date": "2027-04-01", "start": "06:00", "end": "07:00"}
        ).json()
    before = (tmp_path / "reservations.sqlite3").read_bytes()
    with TestClient(create_app(tmp_path)) as client:
        assert client.get("/api/rooms/andes/schedule").json()["weekly"] == weekly
        assert client.get("/api/rooms/andes/exceptions").json()["exceptions"][-1] == {
            "date": "2027-04-01",
            "intervals": [interval("06:00", "22:00")],
        }
        assert client.get("/api/reservations/r-001").json() == updated
        assert free(client, "andes", "2027-04-01") == [interval("07:00", "22:00")]
        assert (
            client.get(
                "/api/availability",
                params={**SEARCH, "date": "2027-04-01", "start": "06:00", "end": "07:00"},
            ).status_code
            == 200
        )
    assert (tmp_path / "reservations.sqlite3").read_bytes() == before


def test_concurrent_opening_change_and_booking_are_consistent(client: TestClient) -> None:
    barrier = Barrier(2)
    day = "2027-04-01"

    def book() -> int:
        barrier.wait()
        return client.post(
            "/api/reservations", json={**BOOKING, "room_id": "andes", "date": day}
        ).status_code

    def close() -> int:
        barrier.wait()
        return client.put(f"/api/rooms/andes/exceptions/{day}", json={"intervals": []}).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        booking, closing = pool.submit(book), pool.submit(close)
        result = (booking.result(), closing.result())
    assert result in [(201, 409), (422, 200)]
    if result[0] == 201:
        assert free(client, "andes", day) == [
            interval("08:00", "09:00"),
            interval("10:00", "20:00"),
        ]
    else:
        assert free(client, "andes", day) == []
