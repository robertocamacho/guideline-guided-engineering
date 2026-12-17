import json

import pytest

from app.main import create_app
from fastapi.testclient import TestClient

D = "2027-03-22"  # a Monday


def book(client, **over):
    body = {"room_id": "andes", "date": D, "start": "09:00", "end": "10:00", "title": "T", "attendees": 2}
    body.update(over)
    return client.post("/api/reservations", json=body)


def err(resp, status, code, field="*"):
    assert resp.status_code == status, resp.text
    e = resp.json()["error"]
    assert e["code"] == code and e["message"]
    if field != "*":
        assert e["field"] == field
    assert set(e) == {"code", "message", "field"}


# --- rooms -----------------------------------------------------------------
def test_seed_rooms_sorted(client):
    r = client.get("/api/rooms")
    assert r.status_code == 200
    assert [x["id"] for x in r.json()["rooms"]] == ["andes", "atacama", "huascaran", "titicaca"]
    assert client.get("/api/rooms/andes").json() == {"id": "andes", "name": "Andes", "capacity": 8}


def test_room_not_found(client):
    err(client.get("/api/rooms/nope"), 404, "room_not_found", None)


def test_create_room_trims_and_persists(client):
    r = client.post("/api/rooms", json={"id": "andes-2", "name": "  Andes Two ", "capacity": 200})
    assert r.status_code == 201 and r.json() == {"id": "andes-2", "name": "Andes Two", "capacity": 200}
    assert client.get("/api/rooms/andes-2").json()["name"] == "Andes Two"
    err(client.post("/api/rooms", json={"id": "andes-2", "name": "x", "capacity": 3}), 409, "room_exists", "id")


@pytest.mark.parametrize("body,field", [
    ({"id": "a", "name": "x", "capacity": 3}, "id"),
    ({"id": "a" * 33, "name": "x", "capacity": 3}, "id"),
    ({"id": "-ab", "name": "x", "capacity": 3}, "id"),
    ({"id": "ab-", "name": "x", "capacity": 3}, "id"),
    ({"id": "a--b", "name": "x", "capacity": 3}, "id"),
    ({"id": "Ab", "name": "x", "capacity": 3}, "id"),
    ({"id": "ab\n", "name": "x", "capacity": 3}, "id"),
    ({"id": 5, "name": "x", "capacity": 3}, "id"),
    ({"id": "ab", "name": "   ", "capacity": 3}, "name"),
    ({"id": "ab", "name": "x" * 81, "capacity": 3}, "name"),
    ({"id": "ab", "name": "x", "capacity": 0}, "capacity"),
    ({"id": "ab", "name": "x", "capacity": 201}, "capacity"),
    ({"id": "ab", "name": "x", "capacity": 3.5}, "capacity"),
    ({"id": "ab", "name": "x", "capacity": "3"}, "capacity"),
    ({"id": "ab", "name": "x", "capacity": True}, "capacity"),
    ({"id": "ab", "name": "x"}, "capacity"),
    ({"id": "ab", "name": "x", "capacity": 3, "extra": 1}, "extra"),
])
def test_create_room_invalid(client, body, field):
    err(client.post("/api/rooms", json=body), 422, "invalid_request", field)
    assert len(client.get("/api/rooms").json()["rooms"]) == 4


def test_malformed_bodies(client):
    err(client.post("/api/rooms", content=b"{bad"), 422, "invalid_request", None)
    err(client.post("/api/rooms", content=b""), 422, "invalid_request", None)
    err(client.post("/api/rooms", json=[1]), 422, "invalid_request", None)
    err(client.post("/api/reservations", content=b"nope"), 422, "invalid_request", None)


# --- availability ------------------------------------------------------------
def avail(client, **q):
    params = {"date": "2027-03-15", "start": "09:00", "end": "10:00", "attendees": "3"}
    params.update(q)
    params = {k: v for k, v in params.items() if v is not None}
    return client.get("/api/availability", params=params)


def test_availability_seed(client):
    r = avail(client)
    assert r.status_code == 200
    j = r.json()
    assert (j["date"], j["start"], j["end"], j["attendees"]) == ("2027-03-15", "09:00", "10:00", 3)
    assert [x["id"] for x in j["rooms"]] == ["titicaca"]  # andes busy, atacama busy, huascaran busy


def test_availability_half_open_and_cancelled(client):
    ids = lambda r: [x["id"] for x in r.json()["rooms"]]
    assert "andes" in ids(avail(client, start="10:00", end="10:30"))   # touching end
    assert "andes" in ids(avail(client, start="08:00", end="09:00"))   # touching start
    assert "andes" not in ids(avail(client, start="08:45", end="09:15"))
    assert "andes" in ids(avail(client, start="13:00", end="14:00"))   # cancelled r-005
    assert "atacama" not in ids(avail(client, attendees="5", start="13:00", end="14:00"))  # capacity 4


@pytest.mark.parametrize("q,field", [
    ({"date": None}, "date"), ({"start": None}, "start"), ({"end": None}, "end"),
    ({"attendees": None}, "attendees"),
    ({"date": "2027-02-30"}, "date"), ({"date": "1999-12-31"}, "date"), ({"date": "2100-01-01"}, "date"),
    ({"date": "2027-3-15"}, "date"),
    ({"start": "9:00"}, "start"), ({"start": "09:10"}, "start"), ({"end": "24:00"}, "end"),
    ({"start": "10:00", "end": "10:00"}, "end"), ({"start": "11:00", "end": "10:00"}, "end"),
    ({"attendees": "0"}, "attendees"), ({"attendees": "-1"}, "attendees"),
    ({"attendees": "x"}, "attendees"), ({"attendees": "2.5"}, "attendees"), ({"attendees": ""}, "attendees"),
    ({"bogus": "1"}, "bogus"),
])
def test_availability_invalid(client, q, field):
    err(avail(client, **q), 422, "invalid_request", field)


def test_availability_repeated(client):
    r = client.get("/api/availability?date=2027-03-15&date=2027-03-16&start=09:00&end=10:00&attendees=1")
    err(r, 422, "invalid_request", "date")


@pytest.mark.parametrize("start,end", [
    ("05:45", "06:15"), ("21:45", "22:15"), ("08:00", "12:15"), ("21:00", "22:30"),
])
def test_availability_outside_hours(client, start, end):
    err(avail(client, start=start, end=end), 422, "outside_opening_hours")


def test_availability_boundaries_ok(client):
    assert avail(client, start="08:00", end="12:00").status_code == 200
    assert avail(client, start="19:45", end="20:00").status_code == 200
    assert avail(client, start="06:00", end="06:15").status_code == 200
    assert avail(client, start="21:45", end="22:00").status_code == 200


# --- free intervals ----------------------------------------------------------
def test_free_intervals(client):
    r = client.get("/api/rooms/andes/free-intervals", params={"date": "2027-03-15"})
    assert r.json() == {"room_id": "andes", "date": "2027-03-15", "intervals": [
        {"start": "08:00", "end": "09:00"}, {"start": "10:00", "end": "10:30"},
        {"start": "11:30", "end": "20:00"}]}
    r = client.get("/api/rooms/huascaran/free-intervals", params={"date": "2027-03-15"})
    assert r.json()["intervals"] == []
    r = client.get("/api/rooms/andes/free-intervals", params={"date": "2027-04-01"})
    assert r.json()["intervals"] == [{"start": "08:00", "end": "20:00"}]


def test_free_intervals_merge_adjacent(client):
    book(client, start="08:00", end="09:00")
    book(client, start="09:00", end="10:00")
    book(client, start="12:00", end="13:00")
    r = client.get("/api/rooms/andes/free-intervals", params={"date": D})
    assert r.json()["intervals"] == [{"start": "10:00", "end": "12:00"}, {"start": "13:00", "end": "20:00"}]


def test_free_intervals_errors(client):
    err(client.get("/api/rooms/nope/free-intervals", params={"date": D}), 404, "room_not_found", None)
    err(client.get("/api/rooms/andes/free-intervals"), 422, "invalid_request", "date")
    err(client.get("/api/rooms/nope/free-intervals"), 422, "invalid_request", "date")
    err(client.get("/api/rooms/andes/free-intervals?date=bad"), 422, "invalid_request", "date")


# --- reservations ------------------------------------------------------------
def test_list_reservations_sorted(client):
    r = client.get("/api/reservations", params={"date": "2027-03-15"})
    rs = r.json()["reservations"]
    assert [x["id"] for x in rs] == ["r-001", "r-002", "r-005", "r-003", "r-006", "r-007", "r-008", "r-004"]
    assert {x["status"] for x in rs} == {"active", "cancelled"}
    r = client.get("/api/reservations", params={"date": "2027-03-15", "room_id": "atacama"})
    assert [x["id"] for x in r.json()["reservations"]] == ["r-003"]
    assert client.get("/api/reservations", params={"date": "2030-01-01"}).json() == {"reservations": []}


def test_list_reservations_errors(client):
    err(client.get("/api/reservations"), 422, "invalid_request", "date")
    err(client.get("/api/reservations", params={"date": D, "room_id": "nope"}), 404, "room_not_found", "room_id")
    err(client.get("/api/reservations?date=%s&room_id=" % D), 422, "invalid_request", "room_id")
    err(client.get("/api/reservations", params={"date": D, "x": "1"}), 422, "invalid_request", "x")


def test_create_and_get(client):
    r = book(client, title="  Hello  ")
    assert r.status_code == 201
    j = r.json()
    assert j["status"] == "active" and j["title"] == "Hello" and j["id"] == "r-010"
    assert client.get(f"/api/reservations/{j['id']}").json() == j
    assert set(j) == {"id", "room_id", "date", "start", "end", "title", "attendees", "status"}
    err(client.get("/api/reservations/zzz"), 404, "reservation_not_found", None)


@pytest.mark.parametrize("over,field", [
    ({"title": "  "}, "title"), ({"title": "x" * 121}, "title"), ({"title": 4}, "title"),
    ({"attendees": 0}, "attendees"), ({"attendees": "2"}, "attendees"), ({"attendees": 1.5}, "attendees"),
    ({"date": "2027-13-01"}, "date"), ({"start": "09:07"}, "start"), ({"end": "9"}, "end"),
    ({"start": "10:00", "end": "09:00"}, "end"), ({"start": "10:00", "end": "10:00"}, "end"),
    ({"room_id": ""}, "room_id"), ({"room_id": 3}, "room_id"), ({"extra": 1}, "extra"),
])
def test_create_invalid(client, over, field):
    err(book(client, **over), 422, "invalid_request", field)


def test_create_missing_field(client):
    body = {"room_id": "andes", "date": D, "start": "09:00", "end": "10:00", "attendees": 2}
    err(client.post("/api/reservations", json=body), 422, "invalid_request", "title")


def test_create_domain_errors(client):
    err(book(client, room_id="nope"), 404, "room_not_found", "room_id")
    err(book(client, start="07:45"), 422, "outside_opening_hours")
    err(book(client, start="19:00", end="20:15"), 422, "outside_opening_hours")
    err(book(client, start="08:00", end="12:15"), 422, "outside_opening_hours")
    assert book(client, start="08:00", end="12:00").status_code == 201
    err(book(client, room_id="atacama", attendees=5), 422, "capacity_exceeded", "attendees")
    assert book(client, room_id="atacama", attendees=4).status_code == 201


def test_invalid_precedes_domain(client):
    err(book(client, room_id="nope", title=""), 422, "invalid_request", "title")
    err(book(client, start="07:00", end="07:00"), 422, "invalid_request", "end")


def test_conflicts_and_adjacent(client):
    assert book(client, start="09:00", end="10:00").status_code == 201
    err(book(client, start="09:30", end="10:30"), 409, "reservation_conflict", None)
    err(book(client, start="08:00", end="11:00"), 409, "reservation_conflict", None)
    err(book(client, start="09:15", end="09:30"), 409, "reservation_conflict", None)
    assert book(client, start="10:00", end="11:00").status_code == 201
    assert book(client, start="08:00", end="09:00").status_code == 201
    assert book(client, room_id="atacama", start="09:00", end="10:00").status_code == 201
    assert book(client, date="2027-03-23", start="09:00", end="10:00").status_code == 201


def test_rejected_changes_nothing(client):
    before = client.get("/api/reservations", params={"date": D}).json()
    book(client, attendees=99)
    book(client, start="07:00")
    assert client.get("/api/reservations", params={"date": D}).json() == before
    nxt = book(client).json()["id"]
    assert nxt == "r-010"


def test_cancel_flow(client):
    rid = book(client).json()["id"]
    err(book(client), 409, "reservation_conflict")
    r = client.post(f"/api/reservations/{rid}/cancel")
    assert r.status_code == 200 and r.json()["status"] == "cancelled"
    assert client.post(f"/api/reservations/{rid}/cancel", json={}).json()["status"] == "cancelled"
    assert book(client).status_code == 201  # cancelled no longer blocks
    ids = [x["id"] for x in avail(client, date=D).json()["rooms"]]
    assert "andes" not in ids  # the new active booking blocks 09:00-10:00 again
    err(client.post("/api/reservations/nope/cancel"), 404, "reservation_not_found", None)
    err(client.post(f"/api/reservations/{rid}/cancel", json={"a": 1}), 422, "invalid_request", "a")
    err(client.post(f"/api/reservations/{rid}/cancel", content=b"{"), 422, "invalid_request", None)


def test_ids_never_reused(client):
    a = book(client).json()["id"]
    client.post(f"/api/reservations/{a}/cancel")
    b = book(client).json()["id"]
    assert a != b


def test_unknown_routes(client):
    err(client.get("/api/nothing"), 404, "not_found", None)
    r = client.delete("/api/rooms/andes")
    assert r.status_code in (404, 405) and "error" in r.json()


# --- persistence ---------------------------------------------------------------
def test_persistence_and_reset(data_dir):
    with TestClient(create_app(data_dir=data_dir)) as c:
        book(c)
        c.post("/api/rooms", json={"id": "new-room", "name": "N", "capacity": 2})
    with TestClient(create_app(data_dir=data_dir)) as c:
        assert c.get("/api/rooms/new-room").status_code == 200
        assert len(c.get("/api/reservations", params={"date": D}).json()["reservations"]) == 1
        assert book(c, start="12:00", end="13:00").json()["id"] == "r-011"
    import shutil
    shutil.rmtree(data_dir)
    with TestClient(create_app(data_dir=data_dir)) as c:
        assert c.get("/api/rooms/new-room").status_code == 404
        assert c.get("/api/reservations", params={"date": D}).json()["reservations"] == []


def test_reads_do_not_modify_db(client, data_dir):
    p = data_dir / "reservations.sqlite3"
    before = p.read_bytes()
    client.get("/api/rooms"); avail(client); client.get("/api/reservations", params={"date": D})
    client.get("/api/rooms/andes/free-intervals", params={"date": D})
    assert p.read_bytes() == before


def test_only_data_dir_written(data_dir, tmp_path):
    TestClient(create_app(data_dir=data_dir))
    assert [p.name for p in data_dir.iterdir()] == ["reservations.sqlite3"]


def test_seed_unchanged_by_app(client):
    from pathlib import Path
    seed = Path(__file__).resolve().parents[2] / "fixtures" / "seed.json"
    assert len(json.loads(seed.read_text())["reservations"]) == 9


def test_concurrent_booking_single_winner(client):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex:
        codes = list(ex.map(lambda _: book(client, start="15:00", end="16:00").status_code, range(8)))
    assert sorted(codes) == [201] + [409] * 7


def test_regression_adjacent_booking_against_seed(client):
    """Half-open intervals: 10:00-10:30 touches Weekly sync (ends 10:00) and Design review (starts 10:30)."""
    r = client.post("/api/reservations", json={
        "room_id": "andes", "date": "2027-03-15", "start": "10:00", "end": "10:30",
        "title": "Client call", "attendees": 4})
    assert r.status_code == 201, r.text
    assert (r.json()["start"], r.json()["end"], r.json()["status"]) == ("10:00", "10:30", "active")
    # genuine overlaps with the seed reservations are still rejected
    for s, e in (("09:30", "10:30"), ("10:15", "10:45"), ("10:00", "10:45"), ("09:45", "10:15")):
        err(client.post("/api/reservations", json={
            "room_id": "andes", "date": "2027-03-15", "start": s, "end": e,
            "title": "X", "attendees": 2}), 409, "reservation_conflict", None)
