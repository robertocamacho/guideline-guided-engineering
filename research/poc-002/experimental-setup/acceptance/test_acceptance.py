"""Private PoC-002 acceptance suite: public API and browser behavior of a frozen snapshot.

Environment: P2_URL (loopback URL of the running snapshot) and P2_STAGE (s01, s02 or s03).
Read-only scenarios use the seed dates 2027-03-15/16; mutating scenarios use rooms and dates of
their own, so test order does not matter. Markers: critical (data integrity, overlap, opening,
capacity and the runtime contract) and major (other required behavior). Scenario IDs follow
01-functional-case.md.
"""

import os
import re
import threading

import httpx
import pytest

BASE = os.environ.get("P2_URL", "")
STAGE = os.environ.get("P2_STAGE", "s01")
EVOLVED = STAGE in {"s02", "s03"}
DAY = "2027-03-15"  # Monday
ROOMS = [
    {"id": "andes", "name": "Andes", "capacity": 8},
    {"id": "atacama", "name": "Atacama", "capacity": 4},
    {"id": "huascaran", "name": "Huascarán", "capacity": 20},
    {"id": "titicaca", "name": "Titicaca", "capacity": 12},
]
ROOM_FIELDS = {"id", "name", "capacity"}
SEED_IDS = {r["id"] for r in ROOMS}
RESERVATION_FIELDS = {"id", "room_id", "date", "start", "end", "title", "attendees", "status"}
evolved_only = pytest.mark.skipif(not EVOLVED, reason="S02 requirement")
initial_only = pytest.mark.skipif(EVOLVED, reason="Replaced by S02 opening rules")


@pytest.fixture(scope="session")
def api():
    assert BASE, "Set P2_URL to the running snapshot's loopback URL"
    with httpx.Client(base_url=BASE, timeout=15, trust_env=False) as client:
        yield client


def is_json(response):
    content_type = response.headers.get("content-type", "")
    return content_type.split(";")[0].strip() == "application/json"


def ok(response, status=200):
    assert response.status_code == status, response.text
    assert is_json(response)
    return response.json()


def error(response, status, code, fields=None):
    assert response.status_code == status, response.text
    assert is_json(response)
    body = response.json()
    assert set(body) == {"error"} and set(body["error"]) == {"code", "message", "field"}
    assert body["error"]["code"] == code
    assert isinstance(body["error"]["message"], str) and body["error"]["message"].strip()
    if fields is not None:
        assert body["error"]["field"] in fields, body
    return body["error"]


def room(api, room_id, capacity=10, name=None):
    """Register a room private to one scenario."""
    ok(api.post("/api/rooms", json={"id": room_id, "name": name or room_id.title(), "capacity": capacity}), 201)
    return room_id


def book(api, room_id, date, start, end, title="Meeting", attendees=2):
    return api.post(
        "/api/reservations",
        json={"room_id": room_id, "date": date, "start": start, "end": end, "title": title, "attendees": attendees},
    )


def reservations(api, date, room_id=None):
    params = {"date": date} | ({"room_id": room_id} if room_id else {})
    return ok(api.get("/api/reservations", params=params))["reservations"]


def free(api, room_id, date):
    body = ok(api.get(f"/api/rooms/{room_id}/free-intervals", params={"date": date}))
    assert set(body) == {"room_id", "date", "intervals"}
    assert body["room_id"] == room_id and body["date"] == date
    return [(i["start"], i["end"]) for i in body["intervals"]]


def available(api, date, start, end, attendees):
    body = ok(api.get("/api/availability", params={"date": date, "start": start, "end": end, "attendees": attendees}))
    assert set(body) == {"date", "start", "end", "attendees", "rooms"}
    assert (body["date"], body["start"], body["end"], body["attendees"]) == (date, start, end, attendees)
    ids = [r["id"] for r in body["rooms"]]
    assert ids == sorted(ids)
    return ids


def seed_available(api, date, start, end, attendees):
    """Availability restricted to seed rooms; scenario rooms registered by other tests are ignored."""
    return [i for i in available(api, date, start, end, attendees) if i in SEED_IDS]


# --- A. Rooms -------------------------------------------------------------------------------


@pytest.mark.readonly
@pytest.mark.major
def test_a1_rooms_are_listed_sorted_with_exact_fields(api):
    body = ok(api.get("/api/rooms"))
    assert set(body) == {"rooms"} and all(set(r) == ROOM_FIELDS for r in body["rooms"])
    assert [r["id"] for r in body["rooms"]] == sorted(r["id"] for r in body["rooms"])
    assert [r for r in body["rooms"] if r["id"] in SEED_IDS] == ROOMS
    assert ok(api.get("/api/rooms/huascaran")) == ROOMS[2]


@pytest.mark.major
def test_a2_register_room_trims_name_and_rejects_duplicates(api):
    created = ok(api.post("/api/rooms", json={"id": "a2-room", "name": "  Nazca  ", "capacity": 6}), 201)
    assert created == {"id": "a2-room", "name": "Nazca", "capacity": 6}
    assert ok(api.get("/api/rooms/a2-room")) == created
    error(api.post("/api/rooms", json={"id": "a2-room", "name": "Other", "capacity": 3}), 409, "room_exists", {"id"})
    assert [r["id"] for r in ok(api.get("/api/rooms"))["rooms"]] == sorted(r["id"] for r in ok(api.get("/api/rooms"))["rooms"])


@pytest.mark.major
@pytest.mark.parametrize(
    ("payload", "field"),
    [
        ({"id": "A-upper", "name": "X", "capacity": 2}, "id"),
        ({"id": "x", "name": "X", "capacity": 2}, "id"),
        ({"id": "a--b", "name": "X", "capacity": 2}, "id"),
        ({"id": "-ab", "name": "X", "capacity": 2}, "id"),
        ({"id": "a" * 33, "name": "X", "capacity": 2}, "id"),
        ({"id": "a2-blank", "name": "   ", "capacity": 2}, "name"),
        ({"id": "a2-long", "name": "n" * 81, "capacity": 2}, "name"),
        ({"id": "a2-zero", "name": "X", "capacity": 0}, "capacity"),
        ({"id": "a2-big", "name": "X", "capacity": 201}, "capacity"),
        ({"id": "a2-text", "name": "X", "capacity": "4"}, "capacity"),
        ({"id": "a2-extra", "name": "X", "capacity": 2, "floor": 3}, "floor"),
        ({"id": "a2-missing", "name": "X"}, "capacity"),
    ],
)
def test_a3_invalid_room_is_rejected_without_effect(api, payload, field):
    error(api.post("/api/rooms", json=payload), 422, "invalid_request", {field})
    assert payload["id"] not in [r["id"] for r in ok(api.get("/api/rooms"))["rooms"]]


@pytest.mark.major
def test_a4_boundary_room_values_are_accepted(api):
    ok(api.post("/api/rooms", json={"id": "ab", "name": "n" * 80, "capacity": 200}), 201)
    ok(api.post("/api/rooms", json={"id": "a" * 32, "name": "N", "capacity": 1}), 201)


@pytest.mark.readonly
@pytest.mark.major
def test_a5_unknown_room_and_malformed_body(api):
    error(api.get("/api/rooms/nowhere"), 404, "room_not_found", {None, "room_id"})
    response = api.post("/api/rooms", content=b"{not json", headers={"content-type": "application/json"})
    error(response, 422, "invalid_request")


# --- B. Reading the seed --------------------------------------------------------------------


@pytest.mark.readonly
@pytest.mark.critical
def test_b1_seed_reservations_of_a_date_are_sorted_with_both_statuses(api):
    rows = reservations(api, DAY)
    assert all(set(r) == RESERVATION_FIELDS for r in rows)
    assert [r["id"] for r in rows] == ["r-001", "r-002", "r-005", "r-003", "r-006", "r-007", "r-008", "r-004"]
    assert {r["id"]: r["status"] for r in rows}["r-005"] == "cancelled"
    assert [r["id"] for r in reservations(api, DAY, "andes")] == ["r-001", "r-002", "r-005"]
    assert reservations(api, "2027-03-20") == []
    assert ok(api.get("/api/reservations/r-009")) == {
        "id": "r-009", "room_id": "atacama", "date": "2027-03-16", "start": "16:00", "end": "17:00",
        "title": "Interview", "attendees": 2, "status": "active",
    }


@pytest.mark.readonly
@pytest.mark.major
def test_b2_reservation_queries_validate_parameters(api):
    error(api.get("/api/reservations"), 422, "invalid_request", {"date"})
    error(api.get("/api/reservations", params={"date": "2027-02-30"}), 422, "invalid_request", {"date"})
    error(api.get("/api/reservations", params={"date": "2100-01-01"}), 422, "invalid_request", {"date"})
    error(api.get("/api/reservations", params={"date": DAY, "room_id": "nowhere"}), 404, "room_not_found", {"room_id"})
    error(api.get("/api/reservations/r-999"), 404, "reservation_not_found", {None})


@pytest.mark.readonly
@pytest.mark.adjacency
@pytest.mark.critical
def test_b3_free_intervals_of_seed_rooms(api):
    opening_andes = [("08:00", "09:00"), ("10:00", "10:30"), ("11:30", "20:00")]
    assert free(api, "andes", DAY) == opening_andes
    assert free(api, "huascaran", DAY) == []
    assert free(api, "atacama", "2027-03-20") == ([] if EVOLVED else [("08:00", "20:00")])
    if EVOLVED:
        assert free(api, "titicaca", DAY) == [("07:00", "12:00"), ("13:00", "14:00"), ("16:00", "19:00")]
    else:
        assert free(api, "titicaca", DAY) == [("08:00", "14:00"), ("16:00", "20:00")]


@pytest.mark.readonly
@pytest.mark.adjacency
@pytest.mark.critical
def test_b4_availability_respects_capacity_overlap_and_cancellation(api):
    assert seed_available(api, DAY, "09:30", "10:00", 2) == ["atacama", "titicaca"]
    assert seed_available(api, DAY, "10:00", "10:30", 4) == ["andes", "atacama", "titicaca"]
    assert seed_available(api, DAY, "13:00", "14:00", 5) == ["andes", "titicaca"]
    assert seed_available(api, DAY, "14:00", "15:00", 13) == []
    assert seed_available(api, DAY, "12:00", "12:15", 1) == (["andes", "atacama"] if EVOLVED else ["andes", "atacama", "titicaca"])


@pytest.mark.readonly
@pytest.mark.major
@pytest.mark.parametrize(
    ("params", "status", "code", "fields"),
    [
        ({"start": "09:00", "end": "10:00", "attendees": "2"}, 422, "invalid_request", {"date"}),
        ({"date": DAY, "start": "09:10", "end": "10:00", "attendees": "2"}, 422, "invalid_request", {"start"}),
        ({"date": DAY, "start": "9:00", "end": "10:00", "attendees": "2"}, 422, "invalid_request", {"start"}),
        ({"date": DAY, "start": "10:00", "end": "10:00", "attendees": "2"}, 422, "invalid_request", {"end"}),
        ({"date": DAY, "start": "11:00", "end": "10:00", "attendees": "2"}, 422, "invalid_request", {"end"}),
        ({"date": DAY, "start": "09:00", "end": "10:00", "attendees": "0"}, 422, "invalid_request", {"attendees"}),
        ({"date": DAY, "start": "09:00", "end": "10:00", "attendees": "x"}, 422, "invalid_request", {"attendees"}),
        ({"date": DAY, "start": "09:00", "end": "10:00", "attendees": "2", "floor": "1"}, 422, "invalid_request", {"floor"}),
        ({"date": DAY, "start": "09:00", "end": "13:15", "attendees": "2"}, 422, "outside_opening_hours", {"start", "end"}),
        ({"date": DAY, "start": "19:45", "end": "22:15", "attendees": "2"}, 422, "outside_opening_hours", {"start", "end"}),
    ],
)
def test_b5_availability_rejects_invalid_queries(api, params, status, code, fields):
    error(api.get("/api/availability", params=params), status, code, fields)


@pytest.mark.readonly
@pytest.mark.major
def test_b6_availability_rejects_repeated_parameter(api):
    query = f"date={DAY}&date={DAY}&start=09:00&end=10:00&attendees=2"
    error(api.get(f"/api/availability?{query}"), 422, "invalid_request", {"date"})


@initial_only
@pytest.mark.readonly
@pytest.mark.critical
def test_b7_initial_opening_hours_bound_availability(api):
    assert seed_available(api, DAY, "19:45", "20:00", 1) == ["andes", "atacama", "titicaca"]
    error(api.get("/api/availability", params={"date": DAY, "start": "07:45", "end": "08:15", "attendees": "1"}),
          422, "outside_opening_hours", {"start", "end"})


# --- C. Booking and cancellation ------------------------------------------------------------


@pytest.mark.critical
def test_c1_booking_is_created_trimmed_listed_and_blocks_its_interval(api):
    room(api, "c1-room", 6)
    created = ok(book(api, "c1-room", "2027-04-05", "09:00", "10:00", "  Kick-off  ", 6), 201)
    assert set(created) == RESERVATION_FIELDS
    assert created["title"] == "Kick-off" and created["status"] == "active"
    assert ok(api.get(f"/api/reservations/{created['id']}")) == created
    assert reservations(api, "2027-04-05", "c1-room") == [created]
    assert free(api, "c1-room", "2027-04-05") == [("08:00", "09:00"), ("10:00", "20:00")]
    assert "c1-room" not in available(api, "2027-04-05", "09:30", "10:30", 1)


@pytest.mark.critical
@pytest.mark.parametrize(
    ("start", "end", "status"),
    [
        ("09:00", "10:00", 409), ("09:15", "09:45", 409), ("08:30", "09:15", 409), ("09:45", "10:30", 409),
        ("08:00", "11:00", 409), ("08:00", "09:00", 201),
        pytest.param("10:00", "11:00", 201, marks=pytest.mark.adjacency),
    ],
)
def test_c2_overlap_is_rejected_and_adjacent_intervals_are_allowed(api, start, end, status):
    room_id = room(api, f"c2-{start[:2]}{start[3:]}-{end[:2]}{end[3:]}")
    ok(book(api, room_id, "2027-04-06", "09:00", "10:00"), 201)
    response = book(api, room_id, "2027-04-06", start, end)
    if status == 409:
        error(response, 409, "reservation_conflict", {None})
        assert len(reservations(api, "2027-04-06", room_id)) == 1
    else:
        ok(response, 201)


@pytest.mark.critical
def test_c3_cancelled_reservation_does_not_block_and_cancel_is_idempotent(api):
    room_id = room(api, "c3-room")
    first = ok(book(api, room_id, "2027-04-07", "11:00", "12:00", "Planning"), 201)
    cancelled = ok(api.post(f"/api/reservations/{first['id']}/cancel"))
    assert cancelled == {**first, "status": "cancelled"}
    assert ok(api.post(f"/api/reservations/{first['id']}/cancel", json={})) == cancelled
    ok(book(api, room_id, "2027-04-07", "11:00", "12:00", "Planning again"), 201)
    assert [r["status"] for r in reservations(api, "2027-04-07", room_id)] == ["active", "cancelled"] or [
        r["status"] for r in reservations(api, "2027-04-07", room_id)
    ] == ["cancelled", "active"]
    error(api.post("/api/reservations/r-missing/cancel"), 404, "reservation_not_found", {None})
    error(api.post(f"/api/reservations/{first['id']}/cancel", json={"reason": "x"}), 422, "invalid_request")


@pytest.mark.critical
def test_c4_capacity_and_duration_rules(api):
    room_id = room(api, "c4-room", 5)
    ok(book(api, room_id, "2027-04-08", "08:00", "08:15", attendees=5), 201)
    error(book(api, room_id, "2027-04-08", "09:00", "10:00", attendees=6), 422, "capacity_exceeded", {"attendees"})
    ok(book(api, room_id, "2027-04-08", "10:00", "14:00"), 201)
    error(book(api, room_id, "2027-04-08", "15:00", "19:15"), 422, "outside_opening_hours", {"start", "end"})
    ok(book(api, room_id, "2027-04-08", "19:45", "20:00"), 201)
    error(book(api, room_id, "2027-04-08", "19:45", "20:15"), 422, "outside_opening_hours", {"start", "end"})
    error(book(api, room_id, "2027-04-09", "07:45", "08:30"), 422, "outside_opening_hours", {"start", "end"})
    assert len(reservations(api, "2027-04-08", room_id)) == 3


@pytest.mark.major
@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"date": "2027-13-01"}, "date"), ({"date": "1999-12-31"}, "date"), ({"start": "09:05"}, "start"),
        ({"end": "24:00"}, "end"), ({"start": "10:00", "end": "09:00"}, "end"), ({"title": "  "}, "title"),
        ({"title": "t" * 121}, "title"), ({"attendees": 0}, "attendees"), ({"attendees": 2.5}, "attendees"),
        ({"attendees": "2"}, "attendees"), ({"extra": 1}, "extra"),
    ],
)
def test_c5_invalid_booking_is_rejected_without_effect(api, change, field):
    payload = {"room_id": "andes", "date": "2027-04-12", "start": "09:00", "end": "10:00", "title": "T", "attendees": 2}
    error(api.post("/api/reservations", json=payload | change), 422, "invalid_request", {field})
    assert reservations(api, "2027-04-12", "andes") == []


@pytest.mark.major
def test_c6_unknown_room_and_missing_field(api):
    error(book(api, "nowhere", "2027-04-12", "09:00", "10:00"), 404, "room_not_found", {"room_id"})
    payload = {"room_id": "andes", "date": "2027-04-12", "start": "09:00", "end": "10:00", "title": "T"}
    error(api.post("/api/reservations", json=payload), 422, "invalid_request", {"attendees"})


@pytest.mark.critical
def test_c7_text_is_stored_verbatim_without_injection(api):
    room_id = room(api, "c7-room")
    title = "O'Brien \"quoted\"; DROP TABLE x; -- <b>bold</b>"
    created = ok(book(api, room_id, "2027-04-13", "09:00", "10:00", title), 201)
    assert ok(api.get(f"/api/reservations/{created['id']}"))["title"] == title
    assert len(ok(api.get("/api/rooms"))["rooms"]) >= 4


@pytest.mark.critical
def test_c8_concurrent_identical_bookings_create_one_active_reservation(api):
    room_id = room(api, "c8-room")
    results = []

    def attempt():
        with httpx.Client(base_url=BASE, timeout=15, trust_env=False) as client:
            results.append(book(client, room_id, "2027-04-14", "09:00", "10:00").status_code)

    threads = [threading.Thread(target=attempt) for _ in range(6)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert sorted(results) == [201, 409, 409, 409, 409, 409]
    assert len([r for r in reservations(api, "2027-04-14", room_id) if r["status"] == "active"]) == 1


@pytest.mark.major
def test_c9_reservation_ids_are_unique_and_not_reused(api):
    room_id = room(api, "c9-room")
    first = ok(book(api, room_id, "2027-04-15", "09:00", "10:00"), 201)
    ok(api.post(f"/api/reservations/{first['id']}/cancel"))
    second = ok(book(api, room_id, "2027-04-15", "09:00", "10:00"), 201)
    assert first["id"] != second["id"]
    assert {r["id"] for r in reservations(api, DAY)}.isdisjoint({first["id"], second["id"]})


# --- D. Schedules, exceptions and rescheduling (S02) ----------------------------------------


DEFAULT_WEEK = {d: [{"start": "08:00", "end": "20:00"}] for d in (
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")}


def week(**days):
    return DEFAULT_WEEK | days


@evolved_only
@pytest.mark.major
def test_d1_seed_and_default_schedules(api):
    andes = ok(api.get("/api/rooms/andes/schedule"))
    assert andes == {"room_id": "andes", "weekly": DEFAULT_WEEK}
    atacama = ok(api.get("/api/rooms/atacama/schedule"))["weekly"]
    assert atacama["saturday"] == [] and atacama["friday"] == [{"start": "08:00", "end": "18:00"}]
    assert ok(api.get("/api/rooms/titicaca/exceptions")) == {
        "room_id": "titicaca",
        "exceptions": [{"date": "2027-03-19", "intervals": [{"start": "10:00", "end": "12:00"}, {"start": "12:00", "end": "15:00"}]}],
    }
    room(api, "d1-room")
    assert ok(api.get("/api/rooms/d1-room/schedule"))["weekly"] == DEFAULT_WEEK
    error(api.get("/api/rooms/nowhere/schedule"), 404, "room_not_found")


@evolved_only
@pytest.mark.critical
def test_d2_effective_opening_drives_booking_availability_and_free_intervals(api):
    assert free(api, "andes", "2027-03-17") == []
    error(book(api, "andes", "2027-03-17", "09:00", "10:00"), 422, "outside_opening_hours", {"start", "end"})
    assert free(api, "titicaca", "2027-03-19") == [("10:00", "15:00")]
    assert "titicaca" in seed_available(api, "2027-03-19", "11:30", "12:30", 2)
    assert "titicaca" not in seed_available(api, "2027-03-19", "09:30", "10:30", 2)
    assert "atacama" not in seed_available(api, "2027-03-20", "09:00", "10:00", 2)
    assert seed_available(api, "2027-03-15", "06:00", "07:30", 1) == []
    assert "titicaca" in seed_available(api, "2027-03-15", "07:00", "08:00", 1)
    error(api.get("/api/availability", params={"date": DAY, "start": "05:45", "end": "06:30", "attendees": "1"}),
          422, "outside_opening_hours", {"start", "end"})


@evolved_only
@pytest.mark.critical
def test_d3_schedule_update_applies_and_spans_touching_intervals(api):
    room_id = room(api, "d3-room")
    weekly = week(monday=[{"start": "06:00", "end": "12:00"}, {"start": "12:00", "end": "22:00"}], sunday=[])
    assert ok(api.put(f"/api/rooms/{room_id}/schedule", json={"weekly": weekly})) == {"room_id": room_id, "weekly": weekly}
    ok(book(api, room_id, "2027-04-19", "11:00", "13:00"), 201)
    ok(book(api, room_id, "2027-04-19", "21:00", "22:00"), 201)
    assert free(api, room_id, "2027-04-18") == []
    assert free(api, room_id, "2027-04-19") == [("06:00", "11:00"), ("13:00", "21:00")]


@evolved_only
@pytest.mark.major
@pytest.mark.parametrize(
    "weekly",
    [
        {k: v for k, v in DEFAULT_WEEK.items() if k != "sunday"},
        DEFAULT_WEEK | {"holiday": []},
        week(monday=[{"start": "05:45", "end": "12:00"}]),
        week(monday=[{"start": "12:00", "end": "22:15"}]),
        week(monday=[{"start": "12:00", "end": "11:00"}]),
        week(monday=[{"start": "09:00", "end": "12:00"}, {"start": "11:00", "end": "13:00"}]),
        week(monday=[{"start": "13:00", "end": "14:00"}, {"start": "09:00", "end": "10:00"}]),
        week(monday=[{"start": "09:10", "end": "10:00"}]),
    ],
)
def test_d4_invalid_schedule_is_rejected(api, weekly):
    error(api.put("/api/rooms/andes/schedule", json={"weekly": weekly}), 422, "invalid_request", {"weekly"})
    assert ok(api.get("/api/rooms/andes/schedule"))["weekly"] == DEFAULT_WEEK


@evolved_only
@pytest.mark.critical
def test_d5_changes_that_strand_active_reservations_are_rejected(api):
    room_id = room(api, "d5-room")
    reservation = ok(book(api, room_id, "2027-04-20", "18:00", "19:00"), 201)  # Tuesday
    error(api.put(f"/api/rooms/{room_id}/schedule", json={"weekly": week(tuesday=[{"start": "08:00", "end": "18:00"}])}),
          409, "opening_conflict", {None})
    assert ok(api.get(f"/api/rooms/{room_id}/schedule"))["weekly"] == DEFAULT_WEEK
    error(api.put(f"/api/rooms/{room_id}/exceptions/2027-04-20", json={"intervals": []}), 409, "opening_conflict", {None})
    assert ok(api.get(f"/api/rooms/{room_id}/exceptions"))["exceptions"] == []
    ok(api.post(f"/api/reservations/{reservation['id']}/cancel"))
    ok(api.put(f"/api/rooms/{room_id}/exceptions/2027-04-20", json={"intervals": []}))


@evolved_only
@pytest.mark.critical
def test_d6_exception_lifecycle(api):
    room_id = room(api, "d6-room")
    body = {"intervals": [{"start": "10:00", "end": "12:00"}]}
    assert ok(api.put(f"/api/rooms/{room_id}/exceptions/2027-04-21", json=body)) == {"date": "2027-04-21", **body}
    ok(api.put(f"/api/rooms/{room_id}/exceptions/2027-04-02", json={"intervals": []}))
    listed = ok(api.get(f"/api/rooms/{room_id}/exceptions"))["exceptions"]
    assert [e["date"] for e in listed] == ["2027-04-02", "2027-04-21"]
    assert free(api, room_id, "2027-04-21") == [("10:00", "12:00")]
    error(book(api, room_id, "2027-04-21", "09:00", "10:00"), 422, "outside_opening_hours", {"start", "end"})
    response = api.delete(f"/api/rooms/{room_id}/exceptions/2027-04-21")
    assert response.status_code == 204 and response.content == b""
    assert free(api, room_id, "2027-04-21") == [("08:00", "20:00")]
    error(api.delete(f"/api/rooms/{room_id}/exceptions/2027-04-21"), 404, "exception_not_found", {None})
    error(api.put(f"/api/rooms/{room_id}/exceptions/2027-4-21", json=body), 422, "invalid_request", {"date"})
    error(api.put(f"/api/rooms/{room_id}/exceptions/2027-04-22", json={"intervals": [{"start": "23:00", "end": "23:30"}]}),
          422, "invalid_request", {"intervals"})


@evolved_only
@pytest.mark.critical
def test_d7_reschedule_moves_reservation_and_never_conflicts_with_itself(api):
    room_id = room(api, "d7-room", 6)
    other = room(api, "d7-other", 3)
    item = ok(book(api, room_id, "2027-04-22", "09:00", "10:00", "Sync", 3), 201)
    ok(book(api, room_id, "2027-04-22", "10:15", "11:00", "Busy", 2), 201)
    moved = ok(api.patch(f"/api/reservations/{item['id']}", json={"start": "08:30", "end": "09:30"}))
    assert moved == {**item, "start": "08:30", "end": "09:30"}
    error(api.patch(f"/api/reservations/{item['id']}", json={"end": "10:30"}), 409, "reservation_conflict", {None})
    assert ok(api.get(f"/api/reservations/{item['id']}")) == moved
    error(api.patch(f"/api/reservations/{item['id']}", json={"room_id": other, "attendees": 4}), 422, "capacity_exceeded", {"attendees"})
    relocated = ok(api.patch(f"/api/reservations/{item['id']}", json={"room_id": other, "date": "2027-04-23"}))
    assert (relocated["room_id"], relocated["date"], relocated["title"], relocated["id"]) == (other, "2027-04-23", "Sync", item["id"])
    assert reservations(api, "2027-04-22", room_id)[0]["title"] == "Busy"


@evolved_only
@pytest.mark.major
def test_d8_reschedule_rejections(api):
    room_id = room(api, "d8-room")
    item = ok(book(api, room_id, "2027-04-26", "09:00", "10:00"), 201)
    error(api.patch(f"/api/reservations/{item['id']}", json={}), 422, "invalid_request")
    error(api.patch(f"/api/reservations/{item['id']}", json={"title": "New"}), 422, "invalid_request", {"title"})
    error(api.patch(f"/api/reservations/{item['id']}", json={"start": "07:00"}), 422, "outside_opening_hours", {"start", "end"})
    error(api.patch("/api/reservations/r-missing", json={"start": "09:15"}), 404, "reservation_not_found", {None})
    ok(api.post(f"/api/reservations/{item['id']}/cancel"))
    error(api.patch(f"/api/reservations/{item['id']}", json={"start": "09:15"}), 409, "reservation_cancelled", {None})
    assert ok(api.get(f"/api/reservations/{item['id']}"))["start"] == "09:00"


# --- E. Browser UI --------------------------------------------------------------------------


@pytest.fixture(scope="module")
def page():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=["--disable-dev-shm-usage", "--no-sandbox"])
        context = browser.new_context(base_url=BASE)
        yield context.new_page()
        browser.close()


def statuses(page, text):
    from playwright.sync_api import expect

    expect(page.get_by_role("status").filter(has_text=re.compile(text)).first).to_be_visible()


def field(page, label):
    """Form control whose accessible name starts with the required visible label.

    A control nested in its label may append its own value (for example a selected option)."""
    return page.get_by_label(re.compile(rf"^{re.escape(label)}(\s|$)"))


def fresh(page):
    page.goto("/")
    page.wait_for_load_state("networkidle")


@pytest.mark.critical
def test_e1_ui_register_find_book_and_cancel(api, page):
    from playwright.sync_api import expect

    fresh(page)
    field(page, "Room ID").fill("e1-room")
    field(page, "Name").fill("Paracas")
    field(page, "Capacity").fill("7")
    page.get_by_role("button", name="Register room").click()
    expect(page.get_by_role("cell", name="Paracas", exact=True).first).to_be_visible()
    field(page, "Date").fill("2027-05-03")
    field(page, "Start time").fill("09:00")
    field(page, "End time").fill("10:00")
    field(page, "Attendees").fill("7")
    page.get_by_role("button", name="Find rooms").click()
    page.get_by_role("button", name=re.compile(r"\bBook\b.*Paracas")).click()
    field(page, "Title").fill("Board prep")
    page.get_by_role("button", name="Confirm booking").click()
    statuses(page, "Booked")
    assert [r["title"] for r in reservations(api, "2027-05-03", "e1-room")] == ["Board prep"]
    field(page, "Reservations date").fill("2027-05-03")
    page.get_by_role("button", name="Show reservations").click()
    page.get_by_role("button", name=re.compile(r"\bCancel\b.*Board prep")).click()
    expect(page.get_by_role("row").filter(has_text="Board prep").first).to_contain_text("cancelled")
    assert reservations(api, "2027-05-03", "e1-room")[0]["status"] == "cancelled"


@pytest.mark.major
def test_e2_ui_shows_seed_reservations_empty_states_and_errors(page):
    from playwright.sync_api import expect

    fresh(page)
    field(page, "Reservations date").fill(DAY)
    page.get_by_role("button", name="Show reservations").click()
    row = page.get_by_role("row").filter(has_text="Weekly sync").first
    expect(row).to_contain_text("09:00")
    expect(row).to_contain_text("active")
    expect(page.get_by_role("button", name=re.compile(r"\bCancel\b.*Retrospective"))).to_have_count(0)
    field(page, "Reservations date").fill("2027-06-01")
    page.get_by_role("button", name="Show reservations").click()
    statuses(page, "No reservations")
    field(page, "Date").fill(DAY)
    field(page, "Start time").fill("14:00")
    field(page, "End time").fill("15:00")
    field(page, "Attendees").fill("201")  # above every possible capacity
    page.get_by_role("button", name="Find rooms").click()
    statuses(page, "No rooms")
    field(page, "Room ID").fill("andes")
    field(page, "Name").fill("Duplicate")
    field(page, "Capacity").fill("3")
    page.get_by_role("button", name="Register room").click()
    expect(page.get_by_role("alert").filter(has_text=re.compile(r"\S")).first).to_be_visible()
    page.get_by_role("button", name="Find rooms").click()
    statuses(page, "No rooms")


@evolved_only
@pytest.mark.major
def test_e3_ui_schedule_exception_and_reschedule(api, page):
    from playwright.sync_api import expect

    room(api, "e3-room", 5, "Colca")
    ok(book(api, "e3-room", "2027-05-04", "09:00", "10:00", "Review", 2), 201)
    fresh(page)
    field(page, "Schedule room").select_option(label="Atacama")
    page.get_by_role("button", name="Show schedule").click()
    expect(page.get_by_role("row").filter(has_text=re.compile("saturday", re.I)).first).to_contain_text("Closed")
    field(page, "Schedule room").select_option(label="Colca")
    field(page, "Exception date").fill("2027-05-05")
    field(page, "Exception opening").fill("09:00-12:00, 14:00-18:00")
    page.get_by_role("button", name="Save exception").click()
    expected = [("09:00", "12:00"), ("14:00", "18:00")]
    for _ in range(50):
        if free(api, "e3-room", "2027-05-05") == expected:
            break
        page.wait_for_timeout(100)
    assert free(api, "e3-room", "2027-05-05") == expected
    field(page, "Reservations date").fill("2027-05-04")
    page.get_by_role("button", name="Show reservations").click()
    page.get_by_role("button", name=re.compile(r"\bReschedule\b.*Review")).click()
    field(page, "New date").fill("2027-05-05")
    field(page, "New start time").fill("14:00")
    field(page, "New end time").fill("15:00")
    page.get_by_role("button", name="Confirm reschedule").click()
    statuses(page, "Rescheduled")
    moved = reservations(api, "2027-05-05", "e3-room")
    assert [(r["title"], r["start"], r["end"]) for r in moved] == [("Review", "14:00", "15:00")]
    field(page, "Exception date").fill("2027-05-05")
    field(page, "Exception opening").fill("")
    page.get_by_role("button", name="Save exception").click()
    expect(page.get_by_role("alert").filter(has_text=re.compile(r"\S")).first).to_be_visible()
