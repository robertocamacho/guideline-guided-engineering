"""T1 evolution acceptance: real API, opening precedence and atomic changes."""

from fastapi.testclient import TestClient


def test_seed_schedule_defaults_and_calendar_exceptions(client: TestClient) -> None:
    weekly = client.get("/api/rooms/andes/schedule").json()
    assert weekly == {
        "room_id": "andes",
        "weekly": {
            "monday": [{"start": "08:00", "end": "20:00"}],
            "tuesday": [{"start": "08:00", "end": "20:00"}],
            "wednesday": [{"start": "08:00", "end": "20:00"}],
            "thursday": [{"start": "08:00", "end": "20:00"}],
            "friday": [{"start": "08:00", "end": "20:00"}],
            "saturday": [{"start": "08:00", "end": "20:00"}],
            "sunday": [{"start": "08:00", "end": "20:00"}],
        },
    }
    assert client.get("/api/rooms/atacama/schedule").json()["weekly"]["sunday"] == []
    assert client.get("/api/rooms/titicaca/schedule").json()["weekly"]["monday"] == [
        {"start": "07:00", "end": "12:00"},
        {"start": "13:00", "end": "19:00"},
    ]
    assert client.get("/api/rooms/andes/exceptions").json() == {
        "room_id": "andes",
        "exceptions": [{"date": "2027-03-17", "intervals": []}],
    }
    assert client.get("/api/rooms/andes/free-intervals?date=2027-03-17").json()["intervals"] == []
    assert client.get("/api/rooms/titicaca/free-intervals?date=2027-03-19").json()["intervals"] == [
        {"start": "10:00", "end": "15:00"}
    ]
    assert (
        client.post("/api/rooms", json={"id": "new-room", "name": "New", "capacity": 2}).status_code
        == 201
    )
    assert client.get("/api/rooms/new-room/schedule").json()["weekly"] == weekly["weekly"]


def test_schedule_replacement_and_touching_openings(client: TestClient) -> None:
    weekly = client.get("/api/rooms/andes/schedule").json()["weekly"]
    weekly["tuesday"] = [{"start": "06:00", "end": "08:00"}, {"start": "08:00", "end": "10:00"}]
    saved = client.put("/api/rooms/andes/schedule", json={"weekly": weekly})
    assert saved.status_code == 200
    assert saved.json() == {"room_id": "andes", "weekly": weekly}
    booking = client.post(
        "/api/reservations",
        json={
            "room_id": "andes",
            "date": "2027-03-16",
            "start": "07:00",
            "end": "09:00",
            "title": "Across touching openings",
            "attendees": 8,
        },
    )
    assert booking.status_code == 201
    assert client.get("/api/rooms/andes/free-intervals?date=2027-03-16").json()["intervals"] == [
        {"start": "06:00", "end": "07:00"},
        {"start": "09:00", "end": "10:00"},
    ]
    weekly["monday"] = []
    rejected = client.put("/api/rooms/andes/schedule", json={"weekly": weekly})
    assert rejected.status_code == 409
    assert rejected.json()["error"]["code"] == "opening_conflict"
    assert rejected.json()["error"]["field"] is None
    assert client.get("/api/rooms/andes/schedule").json() == saved.json()


def test_exception_replace_delete_and_restore_weekly(client: TestClient) -> None:
    path = "/api/rooms/andes/exceptions/2027-03-17"
    assert client.put(path, json={"intervals": [{"start": "20:00", "end": "22:00"}]}).json() == {
        "date": "2027-03-17",
        "intervals": [{"start": "20:00", "end": "22:00"}],
    }
    assert (
        client.put("/api/rooms/andes/exceptions/2027-03-14", json={"intervals": []}).status_code
        == 200
    )
    assert client.get("/api/rooms/andes/exceptions").json()["exceptions"] == [
        {"date": "2027-03-14", "intervals": []},
        {"date": "2027-03-17", "intervals": [{"start": "20:00", "end": "22:00"}]},
    ]
    booked = client.post(
        "/api/reservations",
        json={
            "room_id": "andes",
            "date": "2027-03-17",
            "start": "21:00",
            "end": "22:00",
            "title": "Late",
            "attendees": 1,
        },
    )
    assert booked.status_code == 201
    assert client.delete(path).json()["error"]["code"] == "opening_conflict"
    assert client.put(path, json={"intervals": []}).json()["error"]["code"] == "opening_conflict"
    assert client.post(f"/api/reservations/{booked.json()['id']}/cancel").status_code == 200
    removed = client.delete(path)
    assert removed.status_code == 204
    assert removed.content == b""
    assert client.get("/api/rooms/andes/free-intervals?date=2027-03-17").json()["intervals"] == [
        {"start": "08:00", "end": "20:00"}
    ]
    missing = client.delete(path)
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "exception_not_found"


def test_reschedule_uses_merged_values_and_preserves_identity(client: TestClient) -> None:
    previous = client.get("/api/reservations/r-001").json()
    moved = client.patch("/api/reservations/r-001", json={"start": "09:15", "end": "10:15"})
    assert moved.status_code == 200
    assert moved.json() == {**previous, "start": "09:15", "end": "10:15"}
    assert client.patch("/api/reservations/r-001", json={"attendees": 5}).json() == {
        **moved.json(),
        "attendees": 5,
    }
    changed = client.patch(
        "/api/reservations/r-001",
        json={
            "room_id": "titicaca",
            "date": "2027-03-16",
            "start": "07:00",
            "end": "08:00",
            "attendees": 12,
        },
    )
    assert changed.status_code == 200
    assert changed.json() == {
        **previous,
        "room_id": "titicaca",
        "date": "2027-03-16",
        "start": "07:00",
        "end": "08:00",
        "attendees": 12,
    }
    assert client.get("/api/rooms/andes/free-intervals?date=2027-03-15").json()["intervals"][0] == {
        "start": "08:00",
        "end": "10:30",
    }
