"""Evolution contracts, atomic opening changes, and rescheduling invariants."""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

from backend.app import ROOT, WEEKDAYS, create_app
from test_api import available, booking, client, error


def weekly(*intervals):
    return {day: [dict(item) for item in intervals] for day in WEEKDAYS}


def span(start="08:00", end="20:00"):
    return {"start": start, "end": end}


def schedule_path(room="andes"):
    return f"/api/rooms/{room}/schedule"


def exception_path(day="2027-03-15", room="andes"):
    return f"/api/rooms/{room}/exceptions/{day}"


def free(client, room, day):
    response = client.get(f"/api/rooms/{room}/free-intervals", params={"date": day})
    assert response.status_code == 200
    return response.json()["intervals"]


def test_seed_schedules_exceptions_and_default(client):
    seed = json.loads((ROOT / "fixtures/seed.json").read_text())
    for room in seed["rooms"]:
        key = room["id"]
        assert client.get(schedule_path(key)).json() == {
            "room_id": key,
            "weekly": seed["schedules"].get(key, weekly(span())),
        }
        assert client.get(f"/api/rooms/{key}/exceptions").json() == {
            "room_id": key,
            "exceptions": seed["exceptions"].get(key, []),
        }
    assert (
        client.post(
            "/api/rooms", json={"id": "new", "name": "New", "capacity": 8}
        ).status_code
        == 201
    )
    assert client.get(schedule_path("new")).json() == {
        "room_id": "new",
        "weekly": weekly(span()),
    }


@pytest.mark.parametrize(
    "value",
    [
        None,
        [],
        {},
        {"monday": []},
        {**weekly(), "holiday": []},
        {**weekly(), "monday": None},
        {**weekly(), "monday": {}},
    ],
)
def test_invalid_weekly_shape(client, value):
    error(
        client.put(schedule_path(), json={"weekly": value}),
        422,
        "invalid_request",
        "weekly",
    )


@pytest.mark.parametrize(
    "value",
    [
        None,
        {},
        "",
        [None],
        [[]],
        [{}],
        [span("08:00", "08:00")],
        [span("09:00", "08:00")],
        [span("05:45", "08:00")],
        [span("21:00", "22:15")],
        [span("8:00", "09:00")],
        [span("08:01", "09:00")],
        [span("08:00", "24:00")],
        [{"start": 8, "end": "09:00"}],
        [{**span(), "extra": 1}],
        [span("10:00", "11:00"), span("08:00", "09:00")],
        [span("08:00", "10:00"), span("09:45", "11:00")],
    ],
)
def test_invalid_intervals_and_atomicity(client, value):
    before = client.get(schedule_path()).json()
    error(
        client.put(schedule_path(), json={"weekly": {**weekly(), "monday": value}}),
        422,
        "invalid_request",
        "weekly",
    )
    error(
        client.put(exception_path(), json={"intervals": value}),
        422,
        "invalid_request",
        "intervals",
    )
    assert client.get(schedule_path()).json() == before
    assert client.get("/api/rooms/andes/exceptions").json()["exceptions"] == [
        {"date": "2027-03-17", "intervals": []}
    ]


def test_nested_duplicate_fields_and_unknown_top_fields(client):
    for path, raw, field in [
        (schedule_path(), '{"weekly":{"monday":[],"monday":[]}}', "weekly"),
        (
            exception_path(),
            '{"intervals":[{"start":"08:00","start":"09:00","end":"12:00"}]}',
            "intervals",
        ),
        (exception_path(), '{"intervals":[],"extra":1}', "extra"),
    ]:
        error(
            client.put(path, content=raw, headers={"content-type": "application/json"}),
            422,
            "invalid_request",
            field,
        )


def test_effective_availability_and_free_time(client):
    assert [
        x["id"] for x in available(client, start="07:00", end="08:00").json()["rooms"]
    ] == ["titicaca"]
    assert "titicaca" not in [
        x["id"] for x in available(client, start="11:45", end="13:15").json()["rooms"]
    ]
    assert free(client, "titicaca", "2027-03-15") == [
        span("07:00", "12:00"),
        span("13:00", "14:00"),
        span("16:00", "19:00"),
    ]
    assert free(client, "atacama", "2027-03-20") == []
    assert free(client, "andes", "2027-03-17") == []
    assert free(client, "titicaca", "2027-03-19") == [span("10:00", "15:00")]
    assert [
        x["id"]
        for x in available(
            client, date="2027-03-19", start="11:30", end="13:30"
        ).json()["rooms"]
    ] == ["andes", "atacama", "huascaran", "titicaca"]
    for values in [
        dict(date="2027-03-17"),
        dict(start="07:45", end="08:15"),
        dict(end="20:15", start="19:45"),
    ]:
        error(
            client.post("/api/reservations", json=booking(**values)),
            422,
            "outside_opening_hours",
            "end",
        )


def test_touching_weekly_intervals_and_extended_window(client):
    opens = weekly(
        span("06:00", "08:00"), span("08:00", "12:00"), span("13:00", "22:00")
    )
    response = client.put(schedule_path(), json={"weekly": opens})
    assert response.status_code == 200
    assert response.json() == {"room_id": "andes", "weekly": opens}
    day = "2027-03-18"
    assert free(client, "andes", day) == [
        span("06:00", "12:00"),
        span("13:00", "22:00"),
    ]
    for start, end in [("06:00", "06:15"), ("07:00", "09:00"), ("21:45", "22:00")]:
        assert (
            client.post(
                "/api/reservations", json=booking(date=day, start=start, end=end)
            ).status_code
            == 201
        )
    error(
        client.post(
            "/api/reservations", json=booking(date=day, start="11:30", end="13:30")
        ),
        422,
        "outside_opening_hours",
        "end",
    )
    assert free(client, "andes", day) == [
        span("06:15", "07:00"),
        span("09:00", "12:00"),
        span("13:00", "21:45"),
    ]


def test_opening_conflicts_are_rolled_back_and_cancelled_ignored(client):
    before = client.get(schedule_path()).json()
    error(
        client.put(schedule_path(), json={"weekly": weekly()}),
        409,
        "opening_conflict",
        None,
    )
    assert client.get(schedule_path()).json() == before
    error(
        client.put(exception_path(), json={"intervals": []}),
        409,
        "opening_conflict",
        None,
    )
    assert client.get("/api/rooms/andes/exceptions").json()["exceptions"] == [
        {"date": "2027-03-17", "intervals": []}
    ]
    client.post("/api/reservations/r-001/cancel")
    client.post("/api/reservations/r-002/cancel")
    assert client.put(schedule_path(), json={"weekly": weekly()}).status_code == 200
    assert free(client, "andes", "2027-03-15") == []
    assert (
        client.put(
            exception_path(), json={"intervals": [span("06:00", "22:00")]}
        ).status_code
        == 200
    )
    created = client.post("/api/reservations", json=booking(start="06:00", end="07:00"))
    assert created.status_code == 201
    # Replacing or deleting an exception may invalidate a booking allowed only by it.
    error(
        client.put(exception_path(), json={"intervals": [span()]}),
        409,
        "opening_conflict",
        None,
    )
    error(client.delete(exception_path()), 409, "opening_conflict", None)
    assert free(client, "andes", "2027-03-15") == [span("07:00", "22:00")]
    client.post(f"/api/reservations/{created.json()['id']}/cancel")
    response = client.delete(exception_path())
    assert response.status_code == 204 and response.content == b""
    error(client.delete(exception_path()), 404, "exception_not_found", None)


def test_weekly_change_respects_exceptions_and_sorts_calendar(client):
    assert client.put(exception_path(), json={"intervals": [span()]}).status_code == 200
    assert client.put(schedule_path(), json={"weekly": weekly()}).status_code == 200
    assert free(client, "andes", "2027-03-15") != []
    assert (
        client.put(exception_path("2027-03-14"), json={"intervals": []}).status_code
        == 200
    )
    dates = [
        item["date"]
        for item in client.get("/api/rooms/andes/exceptions").json()["exceptions"]
    ]
    assert dates == ["2027-03-14", "2027-03-15", "2027-03-17"]
    error(client.delete(exception_path()), 409, "opening_conflict", None)


@pytest.mark.parametrize("day", ["2027-02-29", "1999-01-01", "2100-01-01", "2027-3-15"])
def test_exception_date_validation(client, day):
    error(
        client.put(exception_path(day), json={"intervals": []}),
        422,
        "invalid_request",
        "date",
    )
    error(client.delete(exception_path(day)), 422, "invalid_request", "date")


def test_reschedule_self_overlap_partial_and_move_all_fields(client):
    path = "/api/reservations/r-001"
    before = client.get(path).json()
    response = client.patch(path, json={"start": "09:15"})
    assert response.status_code == 200
    assert response.json() == {**before, "start": "09:15"}
    changes = {
        "room_id": "titicaca",
        "date": "2027-03-19",
        "start": "11:00",
        "end": "13:00",
        "attendees": 12,
    }
    response = client.patch(path, json=changes)
    assert response.status_code == 200 and response.json() == {**before, **changes}
    assert client.get(path).json() == response.json()
    assert free(client, "titicaca", "2027-03-19") == [
        span("10:00", "11:00"),
        span("13:00", "15:00"),
    ]
    assert client.patch(path, json=changes).json() == response.json()


@pytest.mark.parametrize(
    "changes,status,code,field",
    [
        ({}, 422, "invalid_request", None),
        ({"title": "new"}, 422, "invalid_request", "title"),
        ({"id": "new"}, 422, "invalid_request", "id"),
        ({"status": "cancelled"}, 422, "invalid_request", "status"),
        ({"room_id": None}, 422, "invalid_request", "room_id"),
        ({"room_id": "missing"}, 404, "room_not_found", "room_id"),
        ({"room_id": "atacama"}, 422, "capacity_exceeded", "attendees"),
        ({"date": "2027-03-17"}, 422, "outside_opening_hours", "end"),
        ({"date": "2027-02-29"}, 422, "invalid_request", "date"),
        ({"start": "10:00"}, 422, "invalid_request", "end"),
        ({"start": "09:01"}, 422, "invalid_request", "start"),
        ({"end": "14:00"}, 422, "outside_opening_hours", "end"),
        ({"end": "10:45"}, 409, "reservation_conflict", None),
        ({"attendees": True}, 422, "invalid_request", "attendees"),
        ({"attendees": 9}, 422, "capacity_exceeded", "attendees"),
    ],
)
def test_rejected_reschedule_is_unchanged(client, changes, status, code, field):
    path = "/api/reservations/r-001"
    before = client.get(path).json()
    error(client.patch(path, json=changes), status, code, field)
    assert client.get(path).json() == before


def test_reschedule_cancelled_unknown_and_validation_precedence(client):
    error(
        client.patch("/api/reservations/r-005", json={"start": "13:15"}),
        409,
        "reservation_cancelled",
        None,
    )
    error(
        client.patch("/api/reservations/r-005", json={"end": "12:00"}),
        422,
        "invalid_request",
        "end",
    )
    error(
        client.patch("/api/reservations/missing", json={"attendees": 1}),
        404,
        "reservation_not_found",
        None,
    )
    error(
        client.patch("/api/reservations/missing", json={"attendees": 0}),
        422,
        "invalid_request",
        "attendees",
    )
    for method, path, value in [
        ("get", schedule_path("missing"), None),
        ("get", "/api/rooms/missing/exceptions", None),
        ("put", schedule_path("missing"), {"weekly": weekly()}),
        ("put", exception_path(room="missing"), {"intervals": []}),
        ("delete", exception_path(room="missing"), None),
    ]:
        response = client.request(
            method, path, **({"json": value} if value is not None else {})
        )
        error(response, 404, "room_not_found", None)
        error(
            client.request(
                method,
                path + "?extra=1",
                **({"json": value} if value is not None else {}),
            ),
            422,
            "invalid_request",
            "extra",
        )


def test_concurrent_schedule_closure_and_booking_preserve_invariant(client):
    # Either closure wins and booking fails, or booking wins and closure fails.
    day = "2027-04-01"
    with ThreadPoolExecutor(max_workers=2) as pool:
        closure = pool.submit(client.put, exception_path(day), json={"intervals": []})
        reservation = pool.submit(
            client.post, "/api/reservations", json=booking(date=day)
        )
        results = closure.result(), reservation.result()
    assert tuple(r.status_code for r in results) in {(200, 422), (409, 201)}


def test_concurrent_reschedules_cannot_overlap(client):
    day = "2027-04-01"
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(
            pool.map(
                lambda key: client.patch(
                    f"/api/reservations/{key}",
                    json={"date": day, "start": "12:00", "end": "13:00"},
                ),
                ["r-001", "r-002"],
            )
        )
    assert sorted(r.status_code for r in results) == [200, 409]


def test_evolution_persistence_read_purity_and_seed_unchanged(tmp_path):
    seed_before = (ROOT / "fixtures/seed.json").read_bytes()
    with TestClient(create_app(tmp_path)) as first:
        assert (
            first.put(
                schedule_path(), json={"weekly": weekly(span("06:00", "22:00"))}
            ).status_code
            == 200
        )
        assert (
            first.put(exception_path("2027-03-18"), json={"intervals": []}).status_code
            == 200
        )
        moved = first.patch(
            "/api/reservations/r-001", json={"date": "2027-03-19"}
        ).json()
    database = tmp_path / "rooms.sqlite3"
    before = hashlib.sha256(database.read_bytes()).hexdigest()
    with TestClient(create_app(tmp_path)) as second:
        assert second.get(schedule_path()).json()["weekly"] == weekly(
            span("06:00", "22:00")
        )
        assert second.get("/api/rooms/andes/exceptions").json()["exceptions"][-1] == {
            "date": "2027-03-18",
            "intervals": [],
        }
        assert second.get("/api/reservations/r-001").json() == moved
        free(second, "andes", "2027-03-18")
        available(second)
    assert hashlib.sha256(database.read_bytes()).hexdigest() == before
    assert (ROOT / "fixtures/seed.json").read_bytes() == seed_before


def test_previous_schema_requires_reset_without_modification(tmp_path):
    import sqlite3

    database = tmp_path / "rooms.sqlite3"
    with sqlite3.connect(database) as db:
        db.execute("CREATE TABLE metadata (key TEXT PRIMARY KEY, value INTEGER)")
    before = database.read_bytes()
    with pytest.raises(RuntimeError, match="reset DATA_DIR"):
        with TestClient(create_app(tmp_path)):
            pass
    assert database.read_bytes() == before
