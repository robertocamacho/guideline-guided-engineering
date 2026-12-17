"""Contract and persistence tests against the actual FastAPI application and SQLite."""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

from backend.app import ROOT, create_app

DAY = "2027-03-15"
ROOM_KEYS = {"id", "name", "capacity"}
RESERVATION_KEYS = {
    "id",
    "room_id",
    "date",
    "start",
    "end",
    "title",
    "attendees",
    "status",
}


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path)) as instance:
        yield instance


def booking(**values):
    return {
        "room_id": "andes",
        "date": DAY,
        "start": "12:00",
        "end": "13:00",
        "title": "Team meeting",
        "attendees": 4,
        **values,
    }


def available(client, **values):
    return client.get(
        "/api/availability",
        params={
            "date": DAY,
            "start": "09:00",
            "end": "10:00",
            "attendees": 4,
            **values,
        },
    )


def error(response, status, code, field):
    assert response.status_code == status, response.text
    assert response.headers["content-type"] == "application/json"
    assert set(response.json()) == {"error"}
    result = response.json()["error"]
    assert set(result) == {"code", "message", "field"}
    assert result["code"] == code
    assert result["field"] == field
    assert isinstance(result["message"], str) and result["message"].strip()


def test_seed_exact_sorted_and_response_shapes(client):
    seed = json.loads((ROOT / "fixtures/seed.json").read_text())
    rooms = client.get("/api/rooms")
    assert rooms.status_code == 200
    assert rooms.json() == {"rooms": sorted(seed["rooms"], key=lambda x: x["id"])}
    for room in rooms.json()["rooms"]:
        assert set(room) == ROOM_KEYS
        assert client.get(f"/api/rooms/{room['id']}").json() == room
    for day in [DAY, "2027-03-16"]:
        response = client.get("/api/reservations", params={"date": day})
        expected = sorted(
            [x for x in seed["reservations"] if x["date"] == day],
            key=lambda x: (x["room_id"], x["start"], x["id"]),
        )
        assert response.json() == {"reservations": expected}
        for reservation in expected:
            assert set(reservation) == RESERVATION_KEYS
            assert (
                client.get(f"/api/reservations/{reservation['id']}").json()
                == reservation
            )


def test_room_registration_trim_and_sort(client):
    response = client.post(
        "/api/rooms", json={"id": "a-2", "name": "  A room  ", "capacity": 200}
    )
    assert response.status_code == 201
    assert response.json() == {"id": "a-2", "name": "A room", "capacity": 200}
    assert client.get("/api/rooms").json()["rooms"][0] == response.json()
    error(
        client.post("/api/rooms", json={"id": "a-2", "name": "Again", "capacity": 8}),
        409,
        "room_exists",
        "id",
    )
    assert client.get("/api/rooms/a-2").json()["name"] == "A room"


@pytest.mark.parametrize("room_id", ["ab", "12", "a-2", "a" * 32, "a-b-c"])
def test_valid_room_ids(client, room_id):
    assert (
        client.post(
            "/api/rooms", json={"id": room_id, "name": "X", "capacity": 1}
        ).status_code
        == 201
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("id", "a"),
        ("id", "a" * 33),
        ("id", "-ab"),
        ("id", "ab-"),
        ("id", "a--b"),
        ("id", "AB"),
        ("id", "ab_cd"),
        ("id", "a b"),
        ("id", "áb"),
        ("id", " ab "),
        ("id", None),
        ("name", ""),
        ("name", "   "),
        ("name", "x" * 81),
        ("name", 12),
        ("capacity", 0),
        ("capacity", 201),
        ("capacity", 1.0),
        ("capacity", True),
        ("capacity", "8"),
        ("capacity", None),
        ("unknown", "value"),
    ],
)
def test_invalid_room_fields(client, field, value):
    values = {"id": "new-room", "name": "Room", "capacity": 8, field: value}
    error(client.post("/api/rooms", json=values), 422, "invalid_request", field)
    assert len(client.get("/api/rooms").json()["rooms"]) == 4


@pytest.mark.parametrize("field", ["id", "name", "capacity"])
def test_missing_room_fields(client, field):
    values = {"id": "new-room", "name": "Room", "capacity": 8}
    del values[field]
    error(client.post("/api/rooms", json=values), 422, "invalid_request", field)


@pytest.mark.parametrize(
    "payload", ["{", "", "null", "[]", '"text"', '{"id":NaN}', '{"id":"ab",}']
)
def test_malformed_bodies(client, payload):
    error(
        client.post(
            "/api/rooms", content=payload, headers={"content-type": "application/json"}
        ),
        422,
        "invalid_request",
        None,
    )


def test_duplicate_json_fields_and_content_type(client):
    error(
        client.post(
            "/api/rooms",
            content='{"id":"ab","id":"cd","name":"X","capacity":1}',
            headers={"content-type": "application/json"},
        ),
        422,
        "invalid_request",
        "id",
    )
    error(
        client.post("/api/rooms", content='{"id":"ab","name":"X","capacity":1}'),
        422,
        "invalid_request",
        None,
    )


def test_availability_filters_and_half_open_intervals(client):
    response = available(client)
    assert response.status_code == 200
    assert response.json() == {
        "date": DAY,
        "start": "09:00",
        "end": "10:00",
        "attendees": 4,
        "rooms": [{"id": "titicaca", "name": "Titicaca", "capacity": 12}],
    }
    assert [
        x["id"] for x in available(client, start="10:00", end="10:30").json()["rooms"]
    ] == ["andes", "atacama", "titicaca"]
    assert available(client, attendees=201).json()["rooms"] == []
    assert [
        x["id"]
        for x in available(client, start="13:00", end="14:00", attendees=8).json()[
            "rooms"
        ]
    ] == ["andes", "titicaca"]
    assert len(available(client, date="2000-01-01", attendees=1).json()["rooms"]) == 3
    assert len(available(client, date="2099-12-31", attendees=1).json()["rooms"]) == 4
    assert len(available(client, attendees=10**100).json()["rooms"]) == 0


@pytest.mark.parametrize(
    "field,value",
    [
        ("date", "1999-12-31"),
        ("date", "2100-01-01"),
        ("date", "2027-02-29"),
        ("date", "2027-4-01"),
        ("date", "2027-13-01"),
        ("start", "8:00"),
        ("start", "09:01"),
        ("start", "24:00"),
        ("end", "10:60"),
        ("end", "09:00"),
        ("end", "08:45"),
        ("attendees", "0"),
        ("attendees", "-1"),
        ("attendees", "1.5"),
        ("attendees", "1.0"),
        ("attendees", "true"),
        ("attendees", " "),
        ("oops", "x"),
    ],
)
def test_invalid_availability(client, field, value):
    error(available(client, **{field: value}), 422, "invalid_request", field)


@pytest.mark.parametrize("field", ["date", "start", "end", "attendees"])
def test_missing_repeated_empty_query_fields(client, field):
    values = {"date": DAY, "start": "09:00", "end": "10:00", "attendees": "4"}
    del values[field]
    error(client.get("/api/availability", params=values), 422, "invalid_request", field)
    values[field] = ""
    error(client.get("/api/availability", params=values), 422, "invalid_request", field)
    values[field] = {"date": DAY, "start": "09:00", "end": "10:00", "attendees": "4"}[
        field
    ]
    error(
        client.get(
            "/api/availability", params=[*values.items(), (field, values[field])]
        ),
        422,
        "invalid_request",
        field,
    )


@pytest.mark.parametrize(
    "start,end",
    [("05:45", "06:15"), ("21:45", "22:15"), ("08:00", "12:15"), ("00:00", "00:15")],
)
def test_opening_hours_and_duration(client, start, end):
    for response in [
        available(client, start=start, end=end),
        client.post("/api/reservations", json=booking(start=start, end=end)),
    ]:
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "outside_opening_hours"
        assert response.json()["error"]["field"] in {"start", "end"}
    assert (
        len(
            client.get("/api/reservations", params={"date": DAY}).json()["reservations"]
        )
        == 8
    )


@pytest.mark.parametrize(
    "start,end",
    [("08:00", "08:15"), ("08:00", "12:00"), ("19:45", "20:00"), ("16:00", "20:00")],
)
def test_valid_boundaries_and_leap_day(client, start, end):
    assert (
        client.post(
            "/api/reservations", json=booking(date="2000-02-29", start=start, end=end)
        ).status_code
        == 201
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("room_id", "X"),
        ("room_id", None),
        ("date", "2027-02-30"),
        ("date", 20270315),
        ("start", "12:01"),
        ("end", "12:00"),
        ("title", ""),
        ("title", "  "),
        ("title", "x" * 121),
        ("title", []),
        ("attendees", True),
        ("attendees", 1.0),
        ("attendees", "4"),
        ("attendees", 0),
        ("attendees", -1),
        ("status", "cancelled"),
        ("id", "mine"),
    ],
)
def test_invalid_reservation_fields(client, field, value):
    error(
        client.post("/api/reservations", json=booking(**{field: value})),
        422,
        "invalid_request",
        field,
    )


@pytest.mark.parametrize(
    "field", ["room_id", "date", "start", "end", "title", "attendees"]
)
def test_missing_reservation_fields(client, field):
    values = booking()
    del values[field]
    error(client.post("/api/reservations", json=values), 422, "invalid_request", field)


def test_booking_capacity_conflicts_cancellation_and_id_uniqueness(client):
    error(
        client.post("/api/reservations", json=booking(attendees=9)),
        422,
        "capacity_exceeded",
        "attendees",
    )
    error(
        client.post("/api/reservations", json=booking(attendees=10**100)),
        422,
        "capacity_exceeded",
        "attendees",
    )
    created = client.post(
        "/api/reservations", json=booking(title="  Planning  ", attendees=8)
    )
    assert created.status_code == 201
    reservation = created.json()
    assert set(reservation) == RESERVATION_KEYS
    assert reservation == {
        **booking(title="Planning", attendees=8),
        "id": reservation["id"],
        "status": "active",
    }
    for start, end in [
        ("12:00", "13:00"),
        ("11:45", "12:15"),
        ("12:45", "13:15"),
        ("11:45", "13:15"),
        ("12:15", "12:45"),
    ]:
        error(
            client.post("/api/reservations", json=booking(start=start, end=end)),
            409,
            "reservation_conflict",
            None,
        )
    assert (
        client.post(
            "/api/reservations", json=booking(start="13:00", end="14:00")
        ).status_code
        == 201
    )
    assert (
        client.post("/api/reservations", json=booking(room_id="atacama")).status_code
        == 201
    )
    assert (
        client.post("/api/reservations", json=booking(date="2027-03-16")).status_code
        == 201
    )
    path = f"/api/reservations/{reservation['id']}/cancel"
    cancelled = client.post(path)
    assert cancelled.status_code == 200
    assert cancelled.json() == {**reservation, "status": "cancelled"}
    assert client.post(path, json={}).json() == cancelled.json()
    new = client.post("/api/reservations", json=booking())
    assert new.status_code == 201
    assert new.json()["id"] != reservation["id"]
    assert (
        client.get(f"/api/reservations/{reservation['id']}").json()["status"]
        == "cancelled"
    )


@pytest.mark.parametrize("operation", ["book", "reschedule"])
@pytest.mark.parametrize(
    "start,end,allowed",
    [
        pytest.param("08:30", "09:00", True, id="ends-at-existing-start"),
        pytest.param("10:00", "10:30", True, id="fills-reported-gap"),
        pytest.param("11:30", "12:00", True, id="starts-at-existing-end"),
        pytest.param("09:45", "10:15", False, id="overlaps-earlier-booking"),
        pytest.param("10:15", "10:45", False, id="overlaps-later-booking"),
    ],
)
def test_half_open_booking_and_rescheduling(client, operation, start, end, allowed):
    # Each case starts from the seed; r-009 is moved from another room/date.
    before = {
        day: client.get("/api/reservations", params={"date": day}).json()
        for day in (DAY, "2027-03-16")
    }
    rooms = available(client, start=start, end=end).json()["rooms"]
    assert any(room["id"] == "andes" for room in rooms) == allowed
    values = booking(start=start, end=end, title="Client call", attendees=4)
    if operation == "book":
        response = client.post("/api/reservations", json=values)
        expected_status = 201
    else:
        values.pop("title")
        response = client.patch("/api/reservations/r-009", json=values)
        expected_status = 200

    if allowed:
        assert response.status_code == expected_status, response.text
        reservation = response.json()
        assert reservation == {
            **values,
            "title": "Client call" if operation == "book" else "Interview",
            "id": reservation["id"] if operation == "book" else "r-009",
            "status": "active",
        }
        assert client.get(f"/api/reservations/{reservation['id']}").json() == reservation
        assert not any(
            room["id"] == "andes"
            for room in available(client, start=start, end=end).json()["rooms"]
        )
    else:
        error(response, 409, "reservation_conflict", None)
        for day, previous in before.items():
            assert client.get("/api/reservations", params={"date": day}).json() == previous


def test_free_intervals_are_maximal(client):
    assert client.get(f"/api/rooms/andes/free-intervals?date={DAY}").json() == {
        "room_id": "andes",
        "date": DAY,
        "intervals": [
            {"start": "08:00", "end": "09:00"},
            {"start": "10:00", "end": "10:30"},
            {"start": "11:30", "end": "20:00"},
        ],
    }
    assert (
        client.get(f"/api/rooms/huascaran/free-intervals?date={DAY}").json()[
            "intervals"
        ]
        == []
    )
    assert client.get("/api/rooms/andes/free-intervals?date=2027-03-17").json()[
        "intervals"
    ] == []
    client.post("/api/reservations/r-001/cancel")
    assert client.get(f"/api/rooms/andes/free-intervals?date={DAY}").json()[
        "intervals"
    ] == [{"start": "08:00", "end": "10:30"}, {"start": "11:30", "end": "20:00"}]


def test_filter_reservations_and_empty_date(client):
    values = client.get(f"/api/reservations?date={DAY}&room_id=andes").json()[
        "reservations"
    ]
    assert len(values) == 3
    assert [row["status"] for row in values] == ["active", "active", "cancelled"]
    assert client.get("/api/reservations?date=2027-04-01").json() == {
        "reservations": []
    }


def test_unknown_entities(client):
    error(client.get("/api/rooms/missing"), 404, "room_not_found", None)
    error(
        client.get(f"/api/rooms/missing/free-intervals?date={DAY}"),
        404,
        "room_not_found",
        None,
    )
    error(
        client.get(f"/api/reservations?date={DAY}&room_id=missing"),
        404,
        "room_not_found",
        "room_id",
    )
    error(
        client.post("/api/reservations", json=booking(room_id="missing")),
        404,
        "room_not_found",
        "room_id",
    )
    error(client.get("/api/reservations/missing"), 404, "reservation_not_found", None)
    error(
        client.post("/api/reservations/missing/cancel"),
        404,
        "reservation_not_found",
        None,
    )


@pytest.mark.parametrize(
    "path",
    [
        "/api/rooms",
        "/api/rooms/andes",
        "/api/reservations/r-001",
        f"/api/reservations?date={DAY}",
        f"/api/rooms/andes/free-intervals?date={DAY}",
    ],
)
def test_unknown_query_rejected_everywhere(client, path):
    error(
        client.get(path + ("&" if "?" in path else "?") + "extra=1"),
        422,
        "invalid_request",
        "extra",
    )


def test_validation_precedes_domain_errors(client):
    error(
        client.post("/api/rooms", json={"id": "andes", "name": "X", "capacity": False}),
        422,
        "invalid_request",
        "capacity",
    )
    error(
        client.post(
            "/api/reservations",
            json=booking(room_id="missing", start="07:00", title=""),
        ),
        422,
        "invalid_request",
        "title",
    )
    error(
        client.post("/api/reservations/missing/cancel", json={"x": 1}),
        422,
        "invalid_request",
        "x",
    )
    error(
        client.get("/api/rooms/missing/free-intervals?date=not-a-date"),
        422,
        "invalid_request",
        "date",
    )
    error(client.get("/api/reservations"), 422, "invalid_request", "date")
    error(
        client.get(f"/api/reservations?date={DAY}&date={DAY}"),
        422,
        "invalid_request",
        "date",
    )
    error(client.get("/api/rooms/andes/free-intervals"), 422, "invalid_request", "date")
    error(
        client.post(
            "/api/reservations/r-001/cancel",
            content="null",
            headers={"content-type": "application/json"},
        ),
        422,
        "invalid_request",
        None,
    )
    assert client.get("/api/reservations/r-001").json()["status"] == "active"


def test_concurrent_conflicting_bookings_only_one_succeeds(client):
    with ThreadPoolExecutor(max_workers=8) as executor:
        responses = list(
            executor.map(
                lambda _: client.post("/api/reservations", json=booking()), range(8)
            )
        )
    assert sorted(r.status_code for r in responses) == [201] + [409] * 7
    listed = client.get(f"/api/reservations?date={DAY}").json()["reservations"]
    assert len([x for x in listed if x["title"] == "Team meeting"]) == 1


def test_concurrent_registration(client):
    with ThreadPoolExecutor(max_workers=4) as executor:
        responses = list(
            executor.map(
                lambda _: client.post(
                    "/api/rooms", json={"id": "new", "name": "New", "capacity": 1}
                ),
                range(4),
            )
        )
    assert sorted(r.status_code for r in responses) == [201, 409, 409, 409]


def test_restart_persistence_read_purity_and_reset(tmp_path):
    data_dir = tmp_path / "data"
    seed_bytes = (ROOT / "fixtures/seed.json").read_bytes()
    with TestClient(create_app(data_dir)) as first:
        first.post("/api/rooms", json={"id": "new", "name": "New", "capacity": 1})
        created = first.post("/api/reservations", json=booking()).json()
        first.post(f"/api/reservations/{created['id']}/cancel")
    db_path = data_dir / "rooms.sqlite3"
    before = hashlib.sha256(db_path.read_bytes()).hexdigest()
    with TestClient(create_app(data_dir)) as second:
        assert second.get("/api/rooms/new").status_code == 200
        assert (
            second.get(f"/api/reservations/{created['id']}").json()["status"]
            == "cancelled"
        )
        second.get(f"/api/reservations?date={DAY}")
        available(second)
        second.get(f"/api/rooms/andes/free-intervals?date={DAY}")
        assert hashlib.sha256(db_path.read_bytes()).hexdigest() == before
        next_reservation = second.post("/api/reservations", json=booking()).json()
        assert next_reservation["id"] != created["id"]
    db_path.unlink()
    with TestClient(create_app(data_dir)) as reset:
        assert len(reset.get("/api/rooms").json()["rooms"]) == 4
        assert reset.get(f"/api/reservations?date={DAY}").json()[
            "reservations"
        ] == sorted(
            json.loads(seed_bytes)["reservations"][:-1],
            key=lambda x: (x["room_id"], x["start"], x["id"]),
        )
    assert (ROOT / "fixtures/seed.json").read_bytes() == seed_bytes


def test_built_ui_and_assets_same_origin(client):
    page = client.get("/")
    assert page.status_code == 200
    assert "text/html" in page.headers["content-type"]
    import re

    for asset in re.findall(r'(?:src|href)="(/assets/[^\"]+)"', page.text):
        assert client.get(asset).status_code == 200
