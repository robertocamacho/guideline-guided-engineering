from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app

D = "2027-03-15"


def book(client: TestClient, **over: Any) -> Any:
    body = {
        "room_id": "atacama",
        "date": D,
        "start": "12:00",
        "end": "13:00",
        "title": "Lunch",
        "attendees": 2,
    }
    body.update(over)
    return client.post("/api/reservations", json=body)


def assert_error(resp: Any, status: int, code: str, field: str | None) -> None:
    assert resp.status_code == status, resp.text
    err = resp.json()["error"]
    assert err["code"] == code
    assert err["field"] == field
    assert isinstance(err["message"], str) and err["message"]


def test_rooms_seeded_and_sorted(client: TestClient) -> None:
    rooms = client.get("/api/rooms").json()["rooms"]
    assert [r["id"] for r in rooms] == ["andes", "atacama", "huascaran", "titicaca"]
    assert client.get("/api/rooms/andes").json() == {"id": "andes", "name": "Andes", "capacity": 8}
    assert_error(client.get("/api/rooms/nope"), 404, "room_not_found", None)


def test_create_room(client: TestClient) -> None:
    r = client.post("/api/rooms", json={"id": "andes-2", "name": "  Andes Two ", "capacity": 6})
    assert r.status_code == 201
    assert r.json() == {"id": "andes-2", "name": "Andes Two", "capacity": 6}
    assert client.get("/api/rooms/andes-2").json()["name"] == "Andes Two"
    again = client.post("/api/rooms", json={"id": "andes-2", "name": "X", "capacity": 1})
    assert_error(again, 409, "room_exists", "id")


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ({"id": "a", "name": "X", "capacity": 1}, "id"),
        ({"id": "A1", "name": "X", "capacity": 1}, "id"),
        ({"id": "-ab", "name": "X", "capacity": 1}, "id"),
        ({"id": "ab-", "name": "X", "capacity": 1}, "id"),
        ({"id": "a--b", "name": "X", "capacity": 1}, "id"),
        ({"id": "a" * 33, "name": "X", "capacity": 1}, "id"),
        ({"id": "ab", "name": "   ", "capacity": 1}, "name"),
        ({"id": "ab", "name": "x" * 81, "capacity": 1}, "name"),
        ({"id": "ab", "name": 5, "capacity": 1}, "name"),
        ({"id": "ab", "name": "X", "capacity": 0}, "capacity"),
        ({"id": "ab", "name": "X", "capacity": 201}, "capacity"),
        ({"id": "ab", "name": "X", "capacity": True}, "capacity"),
        ({"id": "ab", "name": "X", "capacity": "3"}, "capacity"),
        ({"id": "ab", "name": "X", "capacity": 3.5}, "capacity"),
        ({"id": "ab", "name": "X"}, "capacity"),
        ({"id": "ab", "name": "X", "capacity": 3, "extra": 1}, "extra"),
    ],
)
def test_create_room_invalid(client: TestClient, body: dict[str, Any], field: str) -> None:
    assert_error(client.post("/api/rooms", json=body), 422, "invalid_request", field)
    assert len(client.get("/api/rooms").json()["rooms"]) == 4


@pytest.mark.parametrize("raw", [b"", b"{", b"[]", b"null", b"NaN", b'"x"', b"\xff"])
def test_malformed_body(client: TestClient, raw: bytes) -> None:
    r = client.post("/api/rooms", content=raw, headers={"content-type": "application/json"})
    assert_error(r, 422, "invalid_request", None)
    r = client.post("/api/reservations", content=raw)
    assert_error(r, 422, "invalid_request", None)


def test_room_boundaries(client: TestClient) -> None:
    assert (
        client.post("/api/rooms", json={"id": "ab", "name": "x" * 80, "capacity": 200}).status_code
        == 201
    )
    assert (
        client.post("/api/rooms", json={"id": "a" * 32, "name": "x", "capacity": 1}).status_code
        == 201
    )


def test_availability(client: TestClient) -> None:
    q = f"date={D}&start=09:00&end=10:00&attendees=3"
    body = client.get(f"/api/availability?{q}").json()
    assert body["attendees"] == 3
    assert [r["id"] for r in body["rooms"]] == ["titicaca"]
    # touching intervals do not overlap
    q = f"date={D}&start=10:00&end=10:30&attendees=3"
    assert [r["id"] for r in client.get(f"/api/availability?{q}").json()["rooms"]] == [
        "andes",
        "atacama",
        "titicaca",
    ]
    # cancelled reservation blocks nothing
    q = f"date={D}&start=13:00&end=14:00&attendees=1"
    ids = [r["id"] for r in client.get(f"/api/availability?{q}").json()["rooms"]]
    assert "andes" in ids
    # capacity filter
    q = f"date={D}&start=17:00&end=18:00&attendees=9"
    assert [r["id"] for r in client.get(f"/api/availability?{q}").json()["rooms"]] == ["titicaca"]
    q = f"date={D}&start=17:00&end=18:00&attendees=999999999999999999999999999"
    assert client.get(f"/api/availability?{q}").json()["rooms"] == []


@pytest.mark.parametrize(
    "query",
    [
        "",
        "date=2027-03-15&start=09:00&end=10:00",
        "date=2027-02-30&start=09:00&end=10:00&attendees=1",
        "date=1999-12-31&start=09:00&end=10:00&attendees=1",
        "date=2100-01-01&start=09:00&end=10:00&attendees=1",
        "date=2027-3-15&start=09:00&end=10:00&attendees=1",
        "date=2027-03-15&start=9:00&end=10:00&attendees=1",
        "date=2027-03-15&start=09:10&end=10:00&attendees=1",
        "date=2027-03-15&start=09:00&end=24:00&attendees=1",
        "date=2027-03-15&start=10:00&end=10:00&attendees=1",
        "date=2027-03-15&start=11:00&end=10:00&attendees=1",
        "date=2027-03-15&start=09:00&end=10:00&attendees=0",
        "date=2027-03-15&start=09:00&end=10:00&attendees=-1",
        "date=2027-03-15&start=09:00&end=10:00&attendees=1.5",
        "date=2027-03-15&start=09:00&end=10:00&attendees=",
        "date=2027-03-15&start=09:00&end=10:00&attendees=1&attendees=2",
        "date=2027-03-15&start=09:00&end=10:00&attendees=1&foo=1",
    ],
)
def test_availability_invalid(client: TestClient, query: str) -> None:
    r = client.get(f"/api/availability?{query}")
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "invalid_request"


def test_availability_fields(client: TestClient) -> None:
    r = client.get(f"/api/availability?date={D}&start=11:00&end=10:00&attendees=1")
    assert r.json()["error"]["field"] == "end"
    r = client.get(f"/api/availability?date={D}&start=09:00&end=10:00&attendees=x")
    assert r.json()["error"]["field"] == "attendees"


@pytest.mark.parametrize(
    ("start", "end"),
    [("05:45", "06:30"), ("21:30", "22:15"), ("08:00", "12:15"), ("00:00", "01:00")],
)
def test_availability_outside_hours(client: TestClient, start: str, end: str) -> None:
    r = client.get(f"/api/availability?date={D}&start={start}&end={end}&attendees=1")
    assert_error_code(r, 422, "outside_opening_hours")
    assert r.json()["error"]["field"] in ("start", "end")


def assert_error_code(resp: Any, status: int, code: str) -> None:
    assert resp.status_code == status
    assert resp.json()["error"]["code"] == code


def test_availability_hour_limits_ok(client: TestClient) -> None:
    assert (
        client.get(f"/api/availability?date={D}&start=08:00&end=12:00&attendees=1").status_code
        == 200
    )
    assert (
        client.get(f"/api/availability?date={D}&start=19:45&end=20:00&attendees=1").status_code
        == 200
    )


def test_free_intervals(client: TestClient) -> None:
    r = client.get(f"/api/rooms/andes/free-intervals?date={D}").json()
    assert r["room_id"] == "andes" and r["date"] == D
    assert r["intervals"] == [
        {"start": "08:00", "end": "09:00"},
        {"start": "10:00", "end": "10:30"},
        {"start": "11:30", "end": "20:00"},
    ]
    full = client.get(f"/api/rooms/huascaran/free-intervals?date={D}").json()
    assert full["intervals"] == []
    empty = client.get("/api/rooms/andes/free-intervals?date=2027-03-20").json()
    assert empty["intervals"] == [{"start": "08:00", "end": "20:00"}]
    assert_error(client.get("/api/rooms/zzz/free-intervals?date=" + D), 404, "room_not_found", None)
    assert_error(client.get("/api/rooms/andes/free-intervals"), 422, "invalid_request", "date")
    assert_error(client.get("/api/rooms/zzz/free-intervals"), 422, "invalid_request", "date")


def test_free_intervals_overlapping_cancelled_adjacent(client: TestClient) -> None:
    assert book(client, start="08:00", end="09:00").status_code == 201
    assert book(client, start="09:30", end="10:00", title="b").status_code == 201
    got = client.get(f"/api/rooms/atacama/free-intervals?date={D}").json()["intervals"]
    assert got == [{"start": "10:00", "end": "18:00"}]


def test_create_reservation(client: TestClient) -> None:
    r = book(client, title="  Lunch  ")
    assert r.status_code == 201
    body = r.json()
    assert body["status"] == "active" and body["title"] == "Lunch"
    assert body["id"] not in {f"r-00{i}" for i in range(1, 10)}
    assert client.get(f"/api/reservations/{body['id']}").json() == body
    day = client.get(f"/api/reservations?date={D}").json()["reservations"]
    assert body in day
    keys = [(x["room_id"], x["start"], x["id"]) for x in day]
    assert keys == sorted(keys)
    only = client.get(f"/api/reservations?date={D}&room_id=atacama").json()["reservations"]
    assert {x["room_id"] for x in only} == {"atacama"}


def test_conflicts_and_touching(client: TestClient) -> None:
    assert book(client, start="09:30", end="10:00").status_code == 201  # touches r-003
    assert_error(book(client, start="09:15", end="09:45"), 409, "reservation_conflict", None)
    assert_error(book(client, start="08:00", end="09:15"), 409, "reservation_conflict", None)
    assert book(client, start="08:00", end="09:00").status_code == 201
    # cancelled reservation does not block
    assert book(client, room_id="andes", start="13:00", end="14:00").status_code == 201


def test_reservation_errors(client: TestClient) -> None:
    assert_error(book(client, room_id="nope"), 404, "room_not_found", "room_id")
    assert_error(book(client, attendees=5), 422, "capacity_exceeded", "attendees")
    assert book(client, attendees=4).status_code == 201
    assert (
        book(client, start="07:45", end="08:30").json()["error"]["code"] == "outside_opening_hours"
    )
    assert (
        book(client, start="19:00", end="20:15").json()["error"]["code"] == "outside_opening_hours"
    )
    assert book(client, room_id="titicaca", start="09:00", end="13:15").json()["error"]["code"] == (
        "outside_opening_hours"
    )
    assert book(client, room_id="titicaca", start="09:00", end="12:00").status_code == 201
    assert book(client, room_id="titicaca", start="18:45", end="19:00").status_code == 201
    assert book(client, start="09:00", end="09:00").json()["error"]["field"] == "end"
    for bad in (
        {"title": " "},
        {"title": "x" * 121},
        {"attendees": 0},
        {"attendees": "2"},
        {"attendees": 1.0},
        {"date": "2027-13-01"},
        {"start": "09:07"},
        {"room_id": "BAD"},
        {"room_id": None},
        {"unknown": 1},
    ):
        r = book(client, **bad)
        assert r.status_code == 422 and r.json()["error"]["code"] == "invalid_request", bad
    # validation precedes other errors
    assert_error(book(client, room_id="nope", title=""), 422, "invalid_request", "title")
    assert len(client.get(f"/api/reservations?date={D}").json()["reservations"]) == 8 + 3


def test_list_reservations_errors(client: TestClient) -> None:
    assert_error(client.get("/api/reservations"), 422, "invalid_request", "date")
    assert_error(client.get(f"/api/reservations?date={D}&date={D}"), 422, "invalid_request", "date")
    assert_error(
        client.get(f"/api/reservations?date={D}&room_id="), 422, "invalid_request", "room_id"
    )
    assert_error(
        client.get(f"/api/reservations?date={D}&room_id=zz"), 404, "room_not_found", "room_id"
    )
    assert client.get("/api/reservations?date=2030-01-01").json() == {"reservations": []}


def test_cancel(client: TestClient) -> None:
    r = client.post("/api/reservations/r-001/cancel")
    assert r.status_code == 200 and r.json()["status"] == "cancelled"
    assert client.post("/api/reservations/r-001/cancel", json={}).json() == r.json()
    assert client.post("/api/reservations/r-005/cancel").json()["status"] == "cancelled"
    assert_error(client.post("/api/reservations/zzz/cancel"), 404, "reservation_not_found", None)
    assert_error(client.get("/api/reservations/zzz"), 404, "reservation_not_found", None)
    assert_error(
        client.post("/api/reservations/r-002/cancel", json={"a": 1}), 422, "invalid_request", "a"
    )
    assert client.get("/api/reservations/r-002").json()["status"] == "active"
    # slot is free again
    q = f"date={D}&start=09:00&end=10:00&attendees=6"
    assert "andes" in [x["id"] for x in client.get(f"/api/availability?{q}").json()["rooms"]]


def test_ids_never_reused(client: TestClient) -> None:
    first = book(client).json()["id"]
    client.post(f"/api/reservations/{first}/cancel")
    second = book(client).json()["id"]
    assert first != second


def test_unknown_routes_use_error_shape(client: TestClient) -> None:
    r = client.get("/api/nothing")
    assert r.status_code == 404 and r.json()["error"]["code"] == "not_found"
    r = client.delete("/api/rooms")
    assert r.status_code in (404, 405) and "error" in r.json()


def test_persistence_and_reset(data_dir: Path) -> None:
    with TestClient(create_app(data_dir)) as c:
        rid = book(c).json()["id"]
        c.post("/api/rooms", json={"id": "extra", "name": "Extra", "capacity": 3})
        c.post("/api/reservations/r-001/cancel")
    with TestClient(create_app(data_dir)) as c:
        assert c.get(f"/api/reservations/{rid}").status_code == 200
        assert c.get("/api/rooms/extra").status_code == 200
        assert c.get("/api/reservations/r-001").json()["status"] == "cancelled"
        assert book(c, start="15:00", end="16:00").json()["id"] != rid
    for f in data_dir.iterdir():
        f.unlink()
    with TestClient(create_app(data_dir)) as c:
        assert c.get("/api/rooms/extra").status_code == 404
        assert c.get("/api/reservations/r-001").json()["status"] == "active"


def test_reads_do_not_modify_database(client: TestClient, data_dir: Path) -> None:
    db = next(data_dir.glob("*.sqlite3"))
    before = db.read_bytes()
    client.get("/api/rooms")
    client.get(f"/api/reservations?date={D}")
    client.get(f"/api/availability?date={D}&start=09:00&end=10:00&attendees=1")
    assert db.read_bytes() == before


def test_static_serving(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text("<html>app</html>")
    (tmp_path / "assets" / "a.js").write_text("console.log(1)")
    monkeypatch.setattr("backend.main.STATIC_DIR", tmp_path)
    assert client.get("/").text == "<html>app</html>"
    assert client.get("/some/page").text == "<html>app</html>"
    assert client.get("/assets/a.js").text == "console.log(1)"
    assert client.get("/assets/missing.js").status_code == 404
    assert "meeting-rooms" not in client.get("/..%2fpyproject.toml").text
    monkeypatch.setattr("backend.main.STATIC_DIR", tmp_path / "nowhere")
    assert client.get("/").status_code == 404


def test_regression_adjacent_booking_between_touching_reservations(client: TestClient) -> None:
    # andes has Weekly sync 09:00-10:00 and Design review 10:30-11:30 on D.
    resp = book(
        client, room_id="andes", start="10:00", end="10:30", title="Client call", attendees=4
    )
    assert resp.status_code == 201, resp.text
    # Starting exactly where an existing reservation ends is allowed (half-open intervals).
    assert book(client, room_id="andes", start="11:30", end="12:00").status_code == 201
    # A real overlap is still rejected.
    assert_error(
        book(client, room_id="andes", start="09:30", end="10:15"), 409, "reservation_conflict", None
    )
