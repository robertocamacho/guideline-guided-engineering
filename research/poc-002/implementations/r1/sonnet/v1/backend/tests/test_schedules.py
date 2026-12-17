import copy

import pytest

from conftest import *  # noqa: F401,F403
from test_api import err

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MON, TUE, SAT, SUN = "2027-03-15", "2027-03-16", "2027-03-20", "2027-03-21"


def iv(s, e):
    return {"start": s, "end": e}


def week(**over):
    w = {d: [iv("08:00", "20:00")] for d in DAYS}
    w.update(over)
    return w


def book(client, room="andes", date=MON, start="15:00", end="16:00", title="T", attendees=2):
    return client.post("/api/reservations", json={"room_id": room, "date": date, "start": start,
                                                   "end": end, "title": title, "attendees": attendees})


def free(client, room, date):
    return client.get(f"/api/rooms/{room}/free-intervals", params={"date": date}).json()["intervals"]


# --- schedule read / validate ------------------------------------------------
def test_default_and_seeded_schedule(client):
    j = client.get("/api/rooms/andes/schedule").json()
    assert j == {"room_id": "andes", "weekly": week()}
    j = client.get("/api/rooms/atacama/schedule").json()
    assert j["weekly"]["monday"] == [iv("08:00", "18:00")] and j["weekly"]["saturday"] == []
    assert client.get("/api/rooms/titicaca/schedule").json()["weekly"]["monday"] == [iv("07:00", "12:00"), iv("13:00", "19:00")]
    err(client.get("/api/rooms/nope/schedule"), 404, "room_not_found", None)


def test_new_room_has_default_schedule(client):
    client.post("/api/rooms", json={"id": "new-1", "name": "N", "capacity": 4})
    assert client.get("/api/rooms/new-1/schedule").json()["weekly"] == week()


def test_put_schedule_roundtrip(client):
    w = week(monday=[iv("08:00", "12:00"), iv("12:00", "14:00")], tuesday=[], sunday=[iv("06:00", "22:00")])
    r = client.put("/api/rooms/andes/schedule", json={"weekly": w})
    assert r.status_code == 200 and r.json() == {"room_id": "andes", "weekly": w}
    assert client.get("/api/rooms/andes/schedule").json()["weekly"] == w


def bad_weeklies():
    base = week()
    out = []
    m = copy.deepcopy(base); del m["sunday"]; out.append(m)
    m = copy.deepcopy(base); m["funday"] = []; out.append(m)
    out.append([])
    out.append(None)
    out.append(week(monday="x"))
    out.append(week(monday=[{"start": "08:00"}]))
    out.append(week(monday=[{"start": "08:00", "end": "09:00", "x": 1}]))
    out.append(week(monday=[iv("08:07", "09:00")]))
    out.append(week(monday=[iv("09:00", "09:00")]))
    out.append(week(monday=[iv("10:00", "09:00")]))
    out.append(week(monday=[iv("10:00", "12:00"), iv("08:00", "09:00")]))
    out.append(week(monday=[iv("08:00", "10:00"), iv("09:00", "12:00")]))
    out.append(week(monday=[iv("05:45", "09:00")]))
    out.append(week(monday=[iv("21:00", "22:15")]))
    out.append(week(monday=[iv(8, 9)]))
    return out


@pytest.mark.parametrize("w", bad_weeklies())
def test_put_schedule_invalid(client, w):
    err(client.put("/api/rooms/andes/schedule", json={"weekly": w}), 422, "invalid_request", "weekly")
    assert client.get("/api/rooms/andes/schedule").json()["weekly"] == week()


def test_put_schedule_body_errors(client):
    err(client.put("/api/rooms/andes/schedule", json={}), 422, "invalid_request", "weekly")
    err(client.put("/api/rooms/andes/schedule", json={"weekly": week(), "x": 1}), 422, "invalid_request", "x")
    err(client.put("/api/rooms/andes/schedule", content=b"{", headers={"content-type": "application/json"}), 422, "invalid_request", None)
    err(client.put("/api/rooms/nope/schedule", json={"weekly": week()}), 404, "room_not_found", None)


# --- exceptions ----------------------------------------------------------------
def test_seed_exceptions(client):
    assert client.get("/api/rooms/andes/exceptions").json() == {
        "room_id": "andes", "exceptions": [{"date": "2027-03-17", "intervals": []}]}
    assert client.get("/api/rooms/atacama/exceptions").json() == {"room_id": "atacama", "exceptions": []}
    err(client.get("/api/rooms/nope/exceptions"), 404, "room_not_found", None)


def test_exception_crud_sorted(client):
    r = client.put("/api/rooms/andes/exceptions/2027-04-02", json={"intervals": [iv("09:00", "12:00"), iv("14:00", "18:00")]})
    assert r.status_code == 200 and r.json() == {"date": "2027-04-02", "intervals": [iv("09:00", "12:00"), iv("14:00", "18:00")]}
    client.put("/api/rooms/andes/exceptions/2027-01-02", json={"intervals": []})
    assert [e["date"] for e in client.get("/api/rooms/andes/exceptions").json()["exceptions"]] == [
        "2027-01-02", "2027-03-17", "2027-04-02"]
    r = client.put("/api/rooms/andes/exceptions/2027-04-02", json={"intervals": [iv("10:00", "11:00")]})
    assert r.json()["intervals"] == [iv("10:00", "11:00")]
    d = client.delete("/api/rooms/andes/exceptions/2027-04-02")
    assert d.status_code == 204 and d.content == b""
    err(client.delete("/api/rooms/andes/exceptions/2027-04-02"), 404, "exception_not_found", None)
    err(client.delete("/api/rooms/nope/exceptions/2027-04-02"), 404, "room_not_found", None)


def test_exception_validation(client):
    for bad in ("2027-02-30", "2027-3-1", "abc", "2100-01-01"):
        err(client.put(f"/api/rooms/andes/exceptions/{bad}", json={"intervals": []}), 422, "invalid_request", "date")
        err(client.delete(f"/api/rooms/andes/exceptions/{bad}"), 422, "invalid_request", "date")
    for bad in ([iv("05:00", "09:00")], [iv("08:00", "23:00")], [iv("10:00", "11:00"), iv("08:00", "09:00")],
                [iv("08:00", "10:00"), iv("09:00", "11:00")], "x", [1], [iv("09:00", "09:00")]):
        err(client.put("/api/rooms/andes/exceptions/2027-05-01", json={"intervals": bad}), 422, "invalid_request", "intervals")
    err(client.put("/api/rooms/andes/exceptions/2027-05-01", json={}), 422, "invalid_request", "intervals")
    err(client.put("/api/rooms/nope/exceptions/2027-05-01", json={"intervals": []}), 404, "room_not_found", None)


def test_exception_overrides_weekly(client):
    # andes closed on 2027-03-17 (seed): cannot book, no free time, not available
    assert free(client, "andes", "2027-03-17") == []
    err(book(client, date="2027-03-17"), 422, "outside_opening_hours")
    r = client.get("/api/availability", params={"date": "2027-03-17", "start": "09:00", "end": "10:00", "attendees": 1})
    assert "andes" not in [x["id"] for x in r.json()["rooms"]]
    client.delete("/api/rooms/andes/exceptions/2027-03-17")
    assert free(client, "andes", "2027-03-17") == [iv("08:00", "20:00")]


# --- opening rule / availability / free intervals --------------------------------
def test_booking_uses_effective_opening(client):
    err(book(client, room="atacama", date=SAT), 422, "outside_opening_hours")
    err(book(client, room="atacama", date=MON, start="17:30", end="18:30"), 422, "outside_opening_hours")
    assert book(client, room="atacama", date=MON, start="17:00", end="18:00").status_code == 201
    # titicaca: 07-12 and 13-19 with a gap
    assert book(client, room="titicaca", date=MON, start="07:00", end="08:00").status_code == 201
    err(book(client, room="titicaca", date=MON, start="11:30", end="13:30"), 422, "outside_opening_hours")
    err(book(client, room="titicaca", date=MON, start="12:15", end="12:45"), 422, "outside_opening_hours")
    # exception with touching intervals acts as one opening (titicaca 2027-03-19: 10-12, 12-15)
    assert book(client, room="titicaca", date="2027-03-19", start="11:00", end="13:00").status_code == 201
    err(book(client, room="titicaca", date="2027-03-19", start="14:00", end="15:15"), 422, "outside_opening_hours")
    # 4h max still applies
    err(book(client, date=MON, start="15:00", end="19:15"), 422, "outside_opening_hours")


def test_free_intervals_effective(client):
    assert free(client, "atacama", SAT) == []
    assert free(client, "atacama", MON) == [iv("08:00", "09:00"), iv("09:30", "18:00")]
    assert free(client, "atacama", TUE) == [iv("08:00", "16:00"), iv("17:00", "18:00")]
    assert free(client, "titicaca", MON) == [iv("07:00", "12:00"), iv("13:00", "14:00"), iv("16:00", "19:00")]
    assert free(client, "titicaca", "2027-03-19") == [iv("10:00", "15:00")]
    assert free(client, "titicaca", SAT) == [iv("09:00", "13:00")]


def test_free_intervals_merge_touching(client):
    client.put("/api/rooms/andes/schedule", json={"weekly": week(wednesday=[iv("08:00", "12:00"), iv("12:00", "14:00")])})
    assert free(client, "andes", "2027-03-24") == [iv("08:00", "14:00")]
    assert book(client, date="2027-03-24", start="11:00", end="13:00").status_code == 201
    assert free(client, "andes", "2027-03-24") == [iv("08:00", "11:00"), iv("13:00", "14:00")]


def test_availability_effective_opening(client):
    def ids(**p):
        q = {"date": MON, "start": "09:00", "end": "10:00", "attendees": "1"}
        q.update(p)
        r = client.get("/api/availability", params=q)
        assert r.status_code == 200, r.text
        return [x["id"] for x in r.json()["rooms"]]
    assert ids(date=SAT, start="10:00", end="11:00") == ["andes", "huascaran", "titicaca"]
    assert ids(start="18:00", end="19:00") == ["andes", "titicaca"]  # atacama closes 18:00
    assert ids(start="11:30", end="13:30") == ["andes", "atacama"]  # titicaca lunch gap, huascaran busy
    assert ids(start="06:00", end="07:00") == []
    for s, e in (("05:45", "06:15"), ("21:45", "22:15")):
        err(client.get("/api/availability", params={"date": MON, "start": s, "end": e, "attendees": "1"}),
            422, "outside_opening_hours")


# --- opening_conflict -----------------------------------------------------------
def test_schedule_change_conflicts(client):
    assert book(client, date="2027-03-24", start="09:00", end="10:00").status_code == 201
    w = week(wednesday=[iv("10:00", "20:00")])
    err(client.put("/api/rooms/andes/schedule", json={"weekly": w}), 409, "opening_conflict", None)
    assert client.get("/api/rooms/andes/schedule").json()["weekly"] == week()
    # touching intervals are fine
    w = week(wednesday=[iv("08:00", "09:30"), iv("09:30", "12:00")])
    assert client.put("/api/rooms/andes/schedule", json={"weekly": w}).status_code == 200
    # a gap through the reservation is not
    w = week(wednesday=[iv("08:00", "09:30"), iv("09:45", "12:00")])
    err(client.put("/api/rooms/andes/schedule", json={"weekly": w}), 409, "opening_conflict", None)


def test_schedule_ignores_cancelled_and_respects_exceptions(client):
    r = book(client, date="2027-03-24", start="09:00", end="10:00").json()
    client.post(f"/api/reservations/{r['id']}/cancel")
    assert client.put("/api/rooms/andes/schedule", json={"weekly": week(wednesday=[])}).status_code == 200
    # a reservation on an exception date is governed by the exception, not the weekly schedule
    client.put("/api/rooms/andes/exceptions/2027-03-25", json={"intervals": [iv("08:00", "20:00")]})
    assert book(client, date="2027-03-25").status_code == 201
    assert client.put("/api/rooms/andes/schedule", json={"weekly": week(thursday=[])}).status_code == 200


def test_exception_change_conflicts(client):
    assert book(client, date="2027-03-24", start="09:00", end="10:00").status_code == 201
    err(client.put("/api/rooms/andes/exceptions/2027-03-24", json={"intervals": []}), 409, "opening_conflict", None)
    err(client.put("/api/rooms/andes/exceptions/2027-03-24", json={"intervals": [iv("10:00", "12:00")]}), 409, "opening_conflict", None)
    assert client.get("/api/rooms/andes/exceptions").json()["exceptions"] == [{"date": "2027-03-17", "intervals": []}]
    assert client.put("/api/rooms/andes/exceptions/2027-03-24", json={"intervals": [iv("08:00", "10:00")]}).status_code == 200
    # deleting an exception falls back to the weekly schedule, which may not fit
    client.put("/api/rooms/andes/schedule", json={"weekly": week(wednesday=[iv("08:00", "10:00")])})
    assert client.delete("/api/rooms/andes/exceptions/2027-03-24").status_code == 204
    client.put("/api/rooms/andes/exceptions/2027-03-24", json={"intervals": [iv("08:00", "20:00")]})
    client.put("/api/rooms/andes/schedule", json={"weekly": week(wednesday=[])})
    err(client.delete("/api/rooms/andes/exceptions/2027-03-24"), 409, "opening_conflict", None)
    assert client.get("/api/rooms/andes/exceptions").json()["exceptions"][-1]["date"] == "2027-03-24"


# --- reschedule ---------------------------------------------------------------------
def patch(client, rid, **body):
    return client.patch(f"/api/reservations/{rid}", json=body)


def test_reschedule_ok(client):
    r = patch(client, "r-001", start="09:30", end="10:30")  # own previous time never conflicts
    assert r.status_code == 200
    assert r.json() == {"id": "r-001", "room_id": "andes", "date": MON, "start": "09:30", "end": "10:30",
                        "title": "Weekly sync", "attendees": 6, "status": "active"}
    assert client.get("/api/reservations/r-001").json() == r.json()
    r = patch(client, "r-001", room_id="huascaran", date=TUE, start="09:00", end="10:00", attendees=18)
    assert r.status_code == 200 and r.json()["room_id"] == "huascaran" and r.json()["date"] == TUE
    assert [x["id"] for x in client.get("/api/reservations", params={"date": TUE, "room_id": "huascaran"}).json()["reservations"]] == ["r-001"]


def test_reschedule_errors_leave_unchanged(client):
    before = client.get("/api/reservations/r-001").json()
    err(patch(client, "r-001", start="10:30", end="11:00"), 409, "reservation_conflict", None)  # r-002 at 10:30
    err(patch(client, "r-001", start="10:15", end="10:45"), 409, "reservation_conflict", None)
    err(patch(client, "r-001", room_id="atacama", start="09:00", end="09:30", attendees=3), 409, "reservation_conflict", None)
    err(patch(client, "r-001", room_id="atacama", attendees=3), 409, "reservation_conflict", None)
    err(patch(client, "r-001", room_id="atacama", start="10:00", end="11:00"), 422, "capacity_exceeded", "attendees")
    err(patch(client, "r-001", attendees=9), 422, "capacity_exceeded", "attendees")
    err(patch(client, "r-001", date=SAT, room_id="atacama", attendees=3), 422, "outside_opening_hours")
    err(patch(client, "r-001", start="07:00"), 422, "outside_opening_hours")
    err(patch(client, "r-001", end="14:00"), 422, "outside_opening_hours")  # 5h
    err(patch(client, "r-001", date="2027-03-17"), 422, "outside_opening_hours")  # andes closed
    err(patch(client, "r-001", room_id="nope"), 404, "room_not_found", "room_id")
    err(patch(client, "r-001", start="11:00"), 422, "invalid_request", "end")  # end 10:00 now before start
    assert client.get("/api/reservations/r-001").json() == before


def test_reschedule_invalid_and_missing(client):
    err(patch(client, "r-001"), 422, "invalid_request")
    err(patch(client, "r-001", title="x"), 422, "invalid_request", "title")
    err(patch(client, "r-001", status="cancelled"), 422, "invalid_request", "status")
    err(patch(client, "r-001", id="r-9"), 422, "invalid_request", "id")
    err(patch(client, "r-001", date="2027-02-30"), 422, "invalid_request", "date")
    err(patch(client, "r-001", start="9:00"), 422, "invalid_request", "start")
    err(patch(client, "r-001", attendees=0), 422, "invalid_request", "attendees")
    err(patch(client, "r-001", attendees="3"), 422, "invalid_request", "attendees")
    err(patch(client, "r-001", start="10:00", end="09:00"), 422, "invalid_request", "end")
    err(patch(client, "r-001", room_id=""), 422, "invalid_request", "room_id")
    err(client.patch("/api/reservations/r-001", content=b"[", headers={"content-type": "application/json"}),
        422, "invalid_request", None)
    err(patch(client, "r-999", start="09:00"), 404, "reservation_not_found", None)


def test_reschedule_cancelled(client):
    err(patch(client, "r-005", start="14:00", end="15:00"), 409, "reservation_cancelled", None)
    assert client.get("/api/reservations/r-005").json()["status"] == "cancelled"
    # a cancelled reservation blocks nothing, so moving onto its slot works
    assert patch(client, "r-001", start="13:00", end="14:00").status_code == 200


def test_reschedule_into_cancelled_slot_and_seed_touching(client):
    assert patch(client, "r-009", date=MON, room_id="atacama", start="17:00", end="18:00").status_code == 200


def test_persistence_of_schedules(data_dir):
    from app.main import create_app
    from fastapi.testclient import TestClient
    with TestClient(create_app(data_dir=data_dir)) as c:
        c.put("/api/rooms/andes/schedule", json={"weekly": week(tuesday=[iv("09:00", "10:00")])})
        c.put("/api/rooms/andes/exceptions/2027-06-01", json={"intervals": []})
    with TestClient(create_app(data_dir=data_dir)) as c:
        assert c.get("/api/rooms/andes/schedule").json()["weekly"]["tuesday"] == [iv("09:00", "10:00")]
        assert c.get("/api/rooms/andes/exceptions").json()["exceptions"][-1] == {"date": "2027-06-01", "intervals": []}
