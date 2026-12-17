import copy
import sqlite3
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MON = "2027-03-15"
SAT = "2027-03-20"


def err(resp: Any, status: int, code: str, field: str | None) -> None:
    assert resp.status_code == status, resp.text
    e = resp.json()["error"]
    assert (e["code"], e["field"]) == (code, field)
    assert e["message"]


def weekly(**over: list[dict[str, str]]) -> dict[str, Any]:
    base: dict[str, Any] = {d: [{"start": "08:00", "end": "20:00"}] for d in DAYS}
    base.update(over)
    return base


def iv(start: str, end: str) -> dict[str, str]:
    return {"start": start, "end": end}


def book(client: TestClient, **over: Any) -> Any:
    body = {
        "room_id": "andes",
        "date": MON,
        "start": "15:00",
        "end": "16:00",
        "title": "T",
        "attendees": 2,
    }
    body.update(over)
    return client.post("/api/reservations", json=body)


def test_default_and_seeded_schedule(client: TestClient) -> None:
    r = client.get("/api/rooms/andes/schedule").json()
    assert r["room_id"] == "andes"
    assert list(r["weekly"]) == DAYS
    assert all(v == [iv("08:00", "20:00")] for v in r["weekly"].values())
    seeded = client.get("/api/rooms/atacama/schedule").json()["weekly"]
    assert seeded["saturday"] == [] and seeded["monday"] == [iv("08:00", "18:00")]
    assert client.get("/api/rooms/titicaca/schedule").json()["weekly"]["monday"] == [
        iv("07:00", "12:00"),
        iv("13:00", "19:00"),
    ]
    err(client.get("/api/rooms/nope/schedule"), 404, "room_not_found", None)


def test_new_room_has_default_schedule(client: TestClient) -> None:
    client.post("/api/rooms", json={"id": "new-1", "name": "N", "capacity": 3})
    assert client.get("/api/rooms/new-1/schedule").json()["weekly"] == weekly()


def test_put_schedule_roundtrip_and_effect(client: TestClient) -> None:
    w = weekly(monday=[iv("06:00", "12:00"), iv("12:00", "22:00")], sunday=[])
    r = client.put("/api/rooms/atacama/schedule", json={"weekly": w})
    assert r.status_code == 200 and r.json() == {"room_id": "atacama", "weekly": w}
    assert client.get("/api/rooms/atacama/schedule").json()["weekly"] == w
    # touching intervals behave as one opening; may span them
    ok = client.post(
        "/api/reservations",
        json={
            "room_id": "atacama",
            "date": MON,
            "start": "11:00",
            "end": "13:00",
            "title": "x",
            "attendees": 1,
        },
    )
    assert ok.status_code == 201
    free = client.get(f"/api/rooms/atacama/free-intervals?date={MON}").json()["intervals"]
    assert free == [iv("06:00", "09:00"), iv("09:30", "11:00"), iv("13:00", "22:00")]
    assert client.get("/api/rooms/atacama/free-intervals?date=2027-03-21").json()["intervals"] == []


@pytest.mark.parametrize(
    "mutate",
    [
        lambda w: w.pop("monday"),
        lambda w: w.update(funday=[]),
        lambda w: w.update(monday=[iv("09:00", "08:00")]),
        lambda w: w.update(monday=[iv("09:00", "09:00")]),
        lambda w: w.update(monday=[iv("10:00", "12:00"), iv("08:00", "09:00")]),
        lambda w: w.update(monday=[iv("08:00", "12:00"), iv("11:00", "13:00")]),
        lambda w: w.update(monday=[iv("05:45", "12:00")]),
        lambda w: w.update(monday=[iv("08:00", "22:15")]),
        lambda w: w.update(monday=[iv("08:07", "12:00")]),
        lambda w: w.update(monday=[{"start": "08:00"}]),
        lambda w: w.update(monday=[{"start": "08:00", "end": "09:00", "x": 1}]),
        lambda w: w.update(monday="8-12"),
        lambda w: w.update(monday=[5]),
    ],
)
def test_schedule_validation(client: TestClient, mutate: Any) -> None:
    w = copy.deepcopy(weekly())
    mutate(w)
    err(
        client.put("/api/rooms/andes/schedule", json={"weekly": w}),
        422,
        "invalid_request",
        "weekly",
    )
    assert client.get("/api/rooms/andes/schedule").json()["weekly"] == weekly()


def test_schedule_body_errors(client: TestClient) -> None:
    err(client.put("/api/rooms/andes/schedule", json={}), 422, "invalid_request", "weekly")
    err(
        client.put("/api/rooms/andes/schedule", json={"weekly": []}),
        422,
        "invalid_request",
        "weekly",
    )
    err(
        client.put("/api/rooms/andes/schedule", json={"weekly": weekly(), "a": 1}),
        422,
        "invalid_request",
        "a",
    )
    err(client.put("/api/rooms/andes/schedule", content=b"{"), 422, "invalid_request", None)
    err(
        client.put("/api/rooms/nope/schedule", json={"weekly": weekly()}),
        404,
        "room_not_found",
        None,
    )


def test_schedule_opening_conflict(client: TestClient) -> None:
    # r-001 andes Monday 09:00-10:00 active; r-005 cancelled 13:00-14:00
    err(
        client.put(
            "/api/rooms/andes/schedule", json={"weekly": weekly(monday=[iv("10:00", "20:00")])}
        ),
        409,
        "opening_conflict",
        None,
    )
    assert client.get("/api/rooms/andes/schedule").json()["weekly"] == weekly()
    # gap between r-001/r-002 does not matter, cancelled r-005 ignored
    w = weekly(monday=[iv("09:00", "12:00")])
    assert client.put("/api/rooms/andes/schedule", json={"weekly": w}).status_code == 200
    # a gap that cuts an active reservation conflicts
    w = weekly(monday=[iv("08:00", "10:15"), iv("10:30", "12:00")])
    assert client.put("/api/rooms/andes/schedule", json={"weekly": w}).status_code == 200
    w = weekly(monday=[iv("08:00", "10:45"), iv("11:00", "12:00")])
    err(client.put("/api/rooms/andes/schedule", json={"weekly": w}), 409, "opening_conflict", None)


def test_exceptions_crud(client: TestClient) -> None:
    got = client.get("/api/rooms/titicaca/exceptions").json()
    assert got == {
        "room_id": "titicaca",
        "exceptions": [
            {"date": "2027-03-19", "intervals": [iv("10:00", "12:00"), iv("12:00", "15:00")]}
        ],
    }
    assert client.get("/api/rooms/atacama/exceptions").json()["exceptions"] == []
    r = client.put(
        "/api/rooms/atacama/exceptions/2027-04-02", json={"intervals": [iv("09:00", "10:00")]}
    )
    assert r.status_code == 200 and r.json() == {
        "date": "2027-04-02",
        "intervals": [iv("09:00", "10:00")],
    }
    client.put("/api/rooms/atacama/exceptions/2027-04-01", json={"intervals": []})
    client.put(
        "/api/rooms/atacama/exceptions/2027-04-02", json={"intervals": [iv("07:00", "09:00")]}
    )
    dates = client.get("/api/rooms/atacama/exceptions").json()["exceptions"]
    assert dates == [
        {"date": "2027-04-01", "intervals": []},
        {"date": "2027-04-02", "intervals": [iv("07:00", "09:00")]},
    ]
    assert client.get("/api/rooms/atacama/free-intervals?date=2027-04-01").json()["intervals"] == []
    d = client.delete("/api/rooms/atacama/exceptions/2027-04-01")
    assert d.status_code == 204 and d.content == b""
    assert client.get("/api/rooms/atacama/free-intervals?date=2027-04-01").json()["intervals"] == [
        iv("08:00", "18:00")
    ]
    err(client.delete("/api/rooms/atacama/exceptions/2027-04-01"), 404, "exception_not_found", None)
    err(client.delete("/api/rooms/nope/exceptions/2027-04-01"), 404, "room_not_found", None)
    err(client.get("/api/rooms/nope/exceptions"), 404, "room_not_found", None)


@pytest.mark.parametrize(
    "body",
    [
        {"intervals": [iv("12:00", "10:00")]},
        {"intervals": [iv("10:00", "13:00"), iv("12:00", "14:00")]},
        {"intervals": [iv("05:00", "13:00")]},
        {"intervals": "x"},
        {},
    ],
)
def test_exception_validation(client: TestClient, body: Any) -> None:
    err(
        client.put("/api/rooms/andes/exceptions/2027-04-02", json=body),
        422,
        "invalid_request",
        "intervals",
    )


def test_exception_date_validation(client: TestClient) -> None:
    for bad in ("2027-02-30", "2027-4-2", "1999-01-01", "abc"):
        err(
            client.put(f"/api/rooms/andes/exceptions/{bad}", json={"intervals": []}),
            422,
            "invalid_request",
            "date",
        )
        err(client.delete(f"/api/rooms/andes/exceptions/{bad}"), 422, "invalid_request", "date")
    err(
        client.put("/api/rooms/nope/exceptions/2027-04-02", json={"intervals": []}),
        404,
        "room_not_found",
        None,
    )


def test_exception_opening_conflict(client: TestClient) -> None:
    err(
        client.put(f"/api/rooms/andes/exceptions/{MON}", json={"intervals": []}),
        409,
        "opening_conflict",
        None,
    )
    assert client.get("/api/rooms/andes/exceptions").json()["exceptions"][0]["date"] == "2027-03-17"
    assert len(client.get("/api/rooms/andes/exceptions").json()["exceptions"]) == 1
    ok = client.put(
        f"/api/rooms/andes/exceptions/{MON}", json={"intervals": [iv("09:00", "12:00")]}
    )
    assert ok.status_code == 200
    # cancelled reservations are ignored by the check
    client.post("/api/reservations/r-001/cancel")
    client.post("/api/reservations/r-002/cancel")
    closed = client.put(f"/api/rooms/andes/exceptions/{MON}", json={"intervals": []})
    assert closed.status_code == 200


def test_delete_exception_conflict(client: TestClient) -> None:
    client.put("/api/rooms/andes/schedule", json={"weekly": weekly(monday=[iv("09:00", "12:00")])})
    client.put(f"/api/rooms/andes/exceptions/{MON}", json={"intervals": [iv("08:00", "20:00")]})
    assert book(client, start="15:00", end="16:00").status_code == 201
    err(client.delete(f"/api/rooms/andes/exceptions/{MON}"), 409, "opening_conflict", None)
    assert len(client.get("/api/rooms/andes/exceptions").json()["exceptions"]) == 2


def test_booking_uses_effective_opening(client: TestClient) -> None:
    # atacama closed on Saturday; titicaca Saturday 09:00-13:00; titicaca 03-19 (Fri) exception
    r = book(client, room_id="atacama", date=SAT, start="10:00", end="11:00")
    err(r, 422, "outside_opening_hours", "start")
    assert book(client, room_id="titicaca", date=SAT, start="12:00", end="13:00").status_code == 201
    err(
        book(client, room_id="titicaca", date=SAT, start="12:30", end="13:15"),
        422,
        "outside_opening_hours",
        "end",
    )
    # exception 12:00 touching spans
    assert (
        book(client, room_id="titicaca", date="2027-03-19", start="11:00", end="13:00").status_code
        == 201
    )
    err(
        book(client, room_id="titicaca", date="2027-03-19", start="14:00", end="15:15"),
        422,
        "outside_opening_hours",
        "end",
    )
    err(book(client, room_id="andes", date="2027-03-17"), 422, "outside_opening_hours", "start")
    err(
        book(client, room_id="titicaca", date="2027-03-16", start="06:45", end="07:15"),
        422,
        "outside_opening_hours",
        "start",
    )
    # spanning a gap in the weekly schedule is rejected
    err(
        book(client, room_id="titicaca", date="2027-03-16", start="11:00", end="13:00"),
        422,
        "outside_opening_hours",
        "end",
    )
    err(
        book(client, room_id="titicaca", date="2027-03-16", start="07:00", end="12:00").json()
        and book(client, room_id="titicaca", date="2027-03-16", start="07:00", end="12:30"),
        422,
        "outside_opening_hours",
        "end",
    )


def test_availability_with_schedules(client: TestClient) -> None:
    def rooms(date: str, start: str, end: str, n: int = 1) -> list[str]:
        r = client.get(f"/api/availability?date={date}&start={start}&end={end}&attendees={n}")
        assert r.status_code == 200, r.text
        return [x["id"] for x in r.json()["rooms"]]

    assert rooms(SAT, "10:00", "11:00") == ["andes", "huascaran", "titicaca"]
    assert rooms(SAT, "12:00", "14:00") == ["andes", "huascaran"]
    assert "andes" not in rooms("2027-03-17", "10:00", "11:00")
    assert "titicaca" in rooms("2027-03-16", "11:00", "12:00")
    assert "titicaca" not in rooms("2027-03-16", "11:00", "13:00")
    assert "titicaca" in rooms("2027-03-19", "11:00", "13:00")
    assert "atacama" not in rooms("2027-03-16", "17:00", "18:15")
    # 06:00-22:00 window accepted in the query
    assert rooms("2027-03-16", "06:00", "07:00") == []
    for s, e in (("05:45", "06:30"), ("21:00", "22:15")):
        r = client.get(f"/api/availability?date={MON}&start={s}&end={e}&attendees=1")
        err(r, 422, "outside_opening_hours", "start" if s < "06:00" else "end")


def test_free_intervals_with_schedules(client: TestClient) -> None:
    g = lambda room, d: client.get(f"/api/rooms/{room}/free-intervals?date={d}").json()["intervals"]  # noqa: E731
    assert g("titicaca", "2027-03-16") == [iv("07:00", "12:00"), iv("13:00", "19:00")]
    assert g("titicaca", MON) == [iv("07:00", "12:00"), iv("13:00", "14:00"), iv("16:00", "19:00")]
    assert g("titicaca", "2027-03-19") == [iv("10:00", "15:00")]
    assert g("andes", "2027-03-17") == []
    assert g("atacama", SAT) == []


def test_reschedule(client: TestClient) -> None:
    r = client.patch("/api/reservations/r-001", json={"start": "09:30", "end": "10:30"})
    assert r.status_code == 200
    assert r.json() == {
        "id": "r-001",
        "room_id": "andes",
        "date": MON,
        "start": "09:30",
        "end": "10:30",
        "title": "Weekly sync",
        "attendees": 6,
        "status": "active",
    }
    assert client.get("/api/reservations/r-001").json() == r.json()
    # own previous time never conflicts
    assert (
        client.patch("/api/reservations/r-001", json={"start": "09:30", "end": "10:30"}).status_code
        == 200
    )
    moved = client.patch(
        "/api/reservations/r-001",
        json={"room_id": "huascaran", "date": "2027-03-16", "attendees": 7},
    )
    assert moved.json()["room_id"] == "huascaran" and moved.json()["attendees"] == 7
    only_att = client.patch("/api/reservations/r-001", json={"attendees": 9})
    assert only_att.json()["attendees"] == 9


def test_reschedule_errors(client: TestClient) -> None:
    def chk(body: Any, status: int, code: str, field: str | None, rid: str = "r-001") -> None:
        before = client.get(f"/api/reservations/{rid}").json()
        err(client.patch(f"/api/reservations/{rid}", json=body), status, code, field)
        assert client.get(f"/api/reservations/{rid}").json() == before

    chk({}, 422, "invalid_request", None)
    chk({"title": "x"}, 422, "invalid_request", "title")
    chk({"status": "cancelled"}, 422, "invalid_request", "status")
    chk({"id": "r-1"}, 422, "invalid_request", "id")
    chk({"date": "2027-02-30"}, 422, "invalid_request", "date")
    chk({"start": "09:10"}, 422, "invalid_request", "start")
    chk({"attendees": 0}, 422, "invalid_request", "attendees")
    chk({"attendees": "3"}, 422, "invalid_request", "attendees")
    chk({"start": "10:00"}, 422, "invalid_request", "end")
    chk({"end": "08:30"}, 422, "invalid_request", "end")
    chk({"room_id": "nope"}, 404, "room_not_found", "room_id")
    chk({"room_id": "atacama", "attendees": 6}, 422, "capacity_exceeded", "attendees")
    chk({"attendees": 9}, 422, "capacity_exceeded", "attendees")
    chk({"start": "10:15", "end": "11:00"}, 409, "reservation_conflict", None)
    chk({"start": "07:45"}, 422, "outside_opening_hours", "start")
    chk({"end": "14:15"}, 422, "outside_opening_hours", "end")
    chk({"date": "2027-03-17"}, 422, "outside_opening_hours", "start")
    chk({"end": "13:30"}, 422, "outside_opening_hours", "end")
    chk(
        {"room_id": "atacama", "start": "09:00", "end": "09:30", "attendees": 3},
        409,
        "reservation_conflict",
        None,
    )
    chk({"room_id": "atacama", "date": SAT}, 422, "outside_opening_hours", "start")
    chk({"room_id": "huascaran"}, 409, "reservation_conflict", None)
    err(
        client.patch("/api/reservations/r-005", json={"start": "14:00", "end": "15:00"}),
        409,
        "reservation_cancelled",
        None,
    )
    err(
        client.patch("/api/reservations/r-999", json={"attendees": 2}),
        404,
        "reservation_not_found",
        None,
    )
    err(client.patch("/api/reservations/r-001", content=b"[]"), 422, "invalid_request", None)
    err(client.patch("/api/reservations/r-001", content=b"nope"), 422, "invalid_request", None)


def test_reschedule_conflict_ignores_cancelled(client: TestClient) -> None:
    # r-005 is cancelled at 13:00-14:00 in andes; moving r-001 there is fine
    r = client.patch("/api/reservations/r-001", json={"start": "13:00", "end": "14:00"})
    assert r.status_code == 200


def test_persistence_and_reads_do_not_modify(data_dir: Path) -> None:
    with TestClient(create_app(data_dir)) as c:
        c.put("/api/rooms/andes/exceptions/2027-05-01", json={"intervals": [iv("09:00", "10:00")]})
        c.patch("/api/reservations/r-001", json={"attendees": 2})
    db = data_dir / "meeting_rooms.sqlite3"
    before = db.read_bytes()
    with TestClient(create_app(data_dir)) as c:
        c.get("/api/rooms/andes/schedule")
        c.get("/api/rooms/andes/exceptions")
        c.get("/api/rooms/andes/free-intervals?date=2027-05-01")
        assert c.get("/api/reservations/r-001").json()["attendees"] == 2
        assert c.get("/api/rooms/andes/exceptions").json()["exceptions"][-1]["date"] == "2027-05-01"
    assert db.read_bytes() == before
    conn = sqlite3.connect(db)
    assert conn.execute("select count(*) from schedules").fetchone()[0] == 2
