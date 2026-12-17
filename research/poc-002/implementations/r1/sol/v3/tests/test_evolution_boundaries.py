"""T2 invalid documents, opening boundaries, combinations and exact rollback."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from meeting_rooms.api import create_app
from meeting_rooms.openings import default_schedule


@pytest.mark.parametrize(
    "intervals",
    [
        None,
        {},
        "08:00-10:00",
        [None],
        [{"start": "08:00"}],
        [{"start": "08:00", "end": "10:00", "other": 1}],
        [{"start": "8:00", "end": "10:00"}],
        [{"start": "08:01", "end": "10:00"}],
        [{"start": "05:45", "end": "06:00"}],
        [{"start": "22:00", "end": "22:15"}],
        [{"start": "10:00", "end": "10:00"}],
        [{"start": "11:00", "end": "10:00"}],
        [{"start": "10:00", "end": "11:00"}, {"start": "08:00", "end": "09:00"}],
        [{"start": "08:00", "end": "10:00"}, {"start": "09:45", "end": "11:00"}],
    ],
)
def test_invalid_opening_lists_have_owning_field_and_no_effect(
    client: TestClient, intervals: object
) -> None:
    previous = client.get("/api/rooms/andes/exceptions").json()
    invalid_exception = client.put(
        "/api/rooms/andes/exceptions/2027-03-18", json={"intervals": intervals}
    )
    assert invalid_exception.status_code == 422
    assert invalid_exception.json()["error"]["code"] == "invalid_request"
    assert invalid_exception.json()["error"]["field"] == "intervals"
    assert client.get("/api/rooms/andes/exceptions").json() == previous
    weekly = default_schedule().model_dump()
    weekly["thursday"] = intervals
    invalid_schedule = client.put("/api/rooms/andes/schedule", json={"weekly": weekly})
    assert invalid_schedule.status_code == 422
    assert invalid_schedule.json()["error"]["code"] == "invalid_request"
    assert invalid_schedule.json()["error"]["field"] == "weekly"
    assert (
        client.get("/api/rooms/andes/schedule").json()["weekly"] == default_schedule().model_dump()
    )


@pytest.mark.parametrize(
    "weekly", [None, [], {}, {"monday": []}, {**default_schedule().model_dump(), "holiday": []}]
)
def test_weekly_document_requires_exact_seven_days(client: TestClient, weekly: object) -> None:
    response = client.put("/api/rooms/andes/schedule", json={"weekly": weekly})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_request"
    assert response.json()["error"]["field"] == "weekly"


@pytest.mark.parametrize("date", ["2027-02-29", "1999-12-31", "2100-01-01", "2027-3-17", "bad"])
def test_exception_date_validated_on_both_mutations(client: TestClient, date: str) -> None:
    put = client.put(f"/api/rooms/andes/exceptions/{date}", json={"intervals": []})
    delete = client.delete(f"/api/rooms/andes/exceptions/{date}")
    assert put.status_code == 422
    assert delete.status_code == 422
    assert put.json()["error"]["field"] == "date"
    assert delete.json()["error"]["code"] == "invalid_request"
    assert delete.json()["error"]["field"] == "date"


@pytest.mark.parametrize(
    ("path", "raw", "field"),
    [
        ("/api/rooms/andes/schedule", '{"weekly":{"monday":[],"monday":[]}}', "weekly"),
        (
            "/api/rooms/andes/exceptions/2027-03-18",
            '{"intervals":[{"start":"08:00","start":"09:00","end":"10:00"}]}',
            "intervals",
        ),
        ("/api/rooms/andes/exceptions/2027-03-18", '{"intervals":[],"extra":1}', "extra"),
    ],
)
def test_nested_duplicates_and_unknown_fields(
    client: TestClient, path: str, raw: str, field: str
) -> None:
    response = client.put(path, content=raw, headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_request"
    assert response.json()["error"]["field"] == field


@pytest.mark.parametrize(
    ("changes", "status", "code", "field"),
    [
        ({}, 422, "invalid_request", None),
        ({"title": "Changed"}, 422, "invalid_request", "title"),
        ({"status": "cancelled"}, 422, "invalid_request", "status"),
        ({"id": "changed"}, 422, "invalid_request", "id"),
        ({"date": None}, 422, "invalid_request", "date"),
        ({"attendees": True}, 422, "invalid_request", "attendees"),
        ({"attendees": 0}, 422, "invalid_request", "attendees"),
        ({"date": "2027-02-29"}, 422, "invalid_request", "date"),
        ({"start": "10:01"}, 422, "invalid_request", "start"),
        ({"start": "10:00"}, 422, "invalid_request", "end"),
        ({"start": "11:00", "end": "10:00"}, 422, "invalid_request", "end"),
        ({"start": "08:00", "end": "12:15"}, 422, "outside_opening_hours", "end"),
        ({"date": "2027-03-17"}, 422, "outside_opening_hours", "end"),
        ({"attendees": 9}, 422, "capacity_exceeded", "attendees"),
        ({"room_id": "missing"}, 404, "room_not_found", "room_id"),
        ({"start": "09:45", "end": "10:45"}, 409, "reservation_conflict", None),
        ({"room_id": "missing", "attendees": 0}, 422, "invalid_request", "attendees"),
    ],
)
def test_reschedule_rejections_leave_all_values_unchanged(
    client: TestClient, changes: dict[str, object], status: int, code: str, field: str | None
) -> None:
    before = client.get("/api/reservations/r-001").json()
    response = client.patch("/api/reservations/r-001", json=changes)
    assert response.status_code == status
    assert response.json()["error"]["code"] == code
    assert response.json()["error"]["field"] == field
    assert client.get("/api/reservations/r-001").json() == before


def test_cancelled_and_unknown_reservations_cannot_be_moved(client: TestClient) -> None:
    before = client.get("/api/reservations/r-005").json()
    cancelled = client.patch("/api/reservations/r-005", json={"date": "2027-03-18"})
    assert cancelled.status_code == 409
    assert cancelled.json()["error"]["code"] == "reservation_cancelled"
    assert cancelled.json()["error"]["field"] is None
    assert client.get("/api/reservations/r-005").json() == before
    unknown = client.patch("/api/reservations/missing", json={"attendees": 1})
    assert unknown.status_code == 404
    assert unknown.json()["error"]["code"] == "reservation_not_found"


@pytest.mark.parametrize(
    ("date", "start", "end", "expected"),
    [
        ("2027-03-18", "06:00", "06:15", [{"id": "titicaca", "name": "Titicaca", "capacity": 12}]),
        ("2027-03-18", "21:45", "22:00", [{"id": "titicaca", "name": "Titicaca", "capacity": 12}]),
        (
            "2027-03-17",
            "09:00",
            "10:00",
            [
                {"id": "atacama", "name": "Atacama", "capacity": 4},
                {"id": "huascaran", "name": "Huascarán", "capacity": 20},
                {"id": "titicaca", "name": "Titicaca", "capacity": 12},
            ],
        ),
        (
            "2027-03-20",
            "08:00",
            "08:15",
            [
                {"id": "andes", "name": "Andes", "capacity": 8},
                {"id": "huascaran", "name": "Huascarán", "capacity": 20},
            ],
        ),
        (
            "2027-03-16",
            "11:45",
            "13:15",
            [
                {"id": "andes", "name": "Andes", "capacity": 8},
                {"id": "atacama", "name": "Atacama", "capacity": 4},
                {"id": "huascaran", "name": "Huascarán", "capacity": 20},
            ],
        ),
    ],
)
def test_availability_effective_opening_and_query_window(
    client: TestClient, date: str, start: str, end: str, expected: list[dict[str, object]]
) -> None:
    assert (
        client.put(
            "/api/rooms/titicaca/exceptions/2027-03-18",
            json={"intervals": [{"start": "06:00", "end": "22:00"}]},
        ).status_code
        == 200
    )
    response = client.get(
        "/api/availability", params={"date": date, "start": start, "end": end, "attendees": 1}
    )
    assert response.status_code == 200
    assert response.json()["rooms"] == expected


def test_gaps_closure_and_cancelled_history_in_opening_changes(client: TestClient) -> None:
    before = client.get("/api/rooms/andes/exceptions").json()
    gap = client.put(
        "/api/rooms/andes/exceptions/2027-03-15",
        json={
            "intervals": [{"start": "08:00", "end": "09:30"}, {"start": "09:45", "end": "20:00"}]
        },
    )
    assert gap.status_code == 409
    assert gap.json()["error"]["code"] == "opening_conflict"
    assert client.get("/api/rooms/andes/exceptions").json() == before
    assert client.post("/api/reservations/r-001/cancel").status_code == 200
    assert client.post("/api/reservations/r-002/cancel").status_code == 200
    weekly = default_schedule().model_dump()
    weekly["monday"] = []
    assert client.put("/api/rooms/andes/schedule", json={"weekly": weekly}).status_code == 200
    assert client.get("/api/rooms/andes/free-intervals?date=2027-03-15").json()["intervals"] == []


def test_weekly_change_respects_exception_and_delete_checks_fallback(client: TestClient) -> None:
    assert (
        client.put(
            "/api/rooms/andes/exceptions/2027-03-15",
            json={"intervals": [{"start": "09:00", "end": "12:00"}]},
        ).status_code
        == 200
    )
    weekly = default_schedule().model_dump()
    weekly["monday"] = []
    assert client.put("/api/rooms/andes/schedule", json={"weekly": weekly}).status_code == 200
    rejected = client.delete("/api/rooms/andes/exceptions/2027-03-15")
    assert rejected.status_code == 409
    assert rejected.json()["error"]["code"] == "opening_conflict"
    assert client.get("/api/rooms/andes/exceptions").json()["exceptions"][0]["date"] == "2027-03-15"


def test_evolution_durability_read_only_and_byte_exact_rejection(tmp_path: Path) -> None:
    path = tmp_path / "reservations.sqlite3"
    with TestClient(create_app(tmp_path)) as client:
        weekly = default_schedule().model_dump()
        weekly["sunday"] = []
        assert client.put("/api/rooms/andes/schedule", json={"weekly": weekly}).status_code == 200
        assert client.patch("/api/reservations/r-001", json={"attendees": 7}).status_code == 200
        assert (
            client.put("/api/rooms/andes/exceptions/2027-03-18", json={"intervals": []}).status_code
            == 200
        )
    before = path.read_bytes()
    with TestClient(create_app(tmp_path)) as restarted:
        assert restarted.get("/api/rooms/andes/schedule").json()["weekly"] == weekly
        assert restarted.get("/api/rooms/andes/exceptions").json()["exceptions"][-1] == {
            "date": "2027-03-18",
            "intervals": [],
        }
        assert restarted.get("/api/reservations/r-001").json()["attendees"] == 7
        assert (
            restarted.patch("/api/reservations/r-001", json={"date": "2027-03-18"}).status_code
            == 422
        )
        assert (
            restarted.put(
                "/api/rooms/andes/exceptions/2027-03-15", json={"intervals": []}
            ).status_code
            == 409
        )
        weekly["monday"] = []
        assert (
            restarted.put("/api/rooms/andes/schedule", json={"weekly": weekly}).status_code == 409
        )
    assert path.read_bytes() == before


@pytest.mark.parametrize("path", ["/api/rooms/missing/schedule", "/api/rooms/missing/exceptions"])
def test_unknown_opening_rooms(client: TestClient, path: str) -> None:
    response = client.get(path)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "room_not_found"
    assert response.json()["error"]["field"] is None


def test_new_mutations_reject_foreign_origin(client: TestClient) -> None:
    headers = {"Origin": "https://foreign.example"}
    assert (
        client.put(
            "/api/rooms/andes/schedule",
            json={"weekly": default_schedule().model_dump()},
            headers=headers,
        ).status_code
        == 403
    )
    assert (
        client.put(
            "/api/rooms/andes/exceptions/2027-03-18", json={"intervals": []}, headers=headers
        ).status_code
        == 403
    )
    assert (
        client.delete("/api/rooms/andes/exceptions/2027-03-17", headers=headers).status_code == 403
    )
    assert (
        client.patch("/api/reservations/r-001", json={"attendees": 1}, headers=headers).status_code
        == 403
    )
    assert client.get("/api/reservations/r-001").json()["attendees"] == 6


@pytest.mark.parametrize(
    ("start", "end"), [("05:45", "06:00"), ("22:00", "22:15"), ("06:00", "10:15")]
)
def test_availability_rejects_outside_query_window_or_duration(
    client: TestClient, start: str, end: str
) -> None:
    response = client.get(
        "/api/availability",
        params={"date": "2027-03-18", "start": start, "end": end, "attendees": 1},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "outside_opening_hours"


@pytest.mark.parametrize(("start", "end"), [("06:00", "06:15"), ("21:45", "22:00")])
def test_reservation_at_extended_opening_boundaries(
    client: TestClient, start: str, end: str
) -> None:
    assert (
        client.put(
            "/api/rooms/andes/exceptions/2027-03-18",
            json={"intervals": [{"start": "06:00", "end": "22:00"}]},
        ).status_code
        == 200
    )
    response = client.post(
        "/api/reservations",
        json={
            "room_id": "andes",
            "date": "2027-03-18",
            "start": start,
            "end": end,
            "title": "Boundary",
            "attendees": 8,
        },
    )
    assert response.status_code == 201
    assert response.json()["start"] == start
    assert response.json()["end"] == end


def test_reservation_cannot_span_a_gap_or_change_to_a_smaller_room(client: TestClient) -> None:
    gap = client.post(
        "/api/reservations",
        json={
            "room_id": "titicaca",
            "date": "2027-03-18",
            "start": "11:45",
            "end": "13:15",
            "title": "Gap",
            "attendees": 1,
        },
    )
    assert gap.status_code == 422
    assert gap.json()["error"]["code"] == "outside_opening_hours"
    move = client.patch(
        "/api/reservations/r-001", json={"room_id": "atacama", "date": "2027-03-18"}
    )
    assert move.status_code == 422
    assert move.json()["error"]["code"] == "capacity_exceeded"
    assert client.get("/api/reservations/r-001").json()["room_id"] == "andes"


def test_unknown_room_mutations_validate_before_lookup(client: TestClient) -> None:
    schedule = client.put(
        "/api/rooms/missing/schedule", json={"weekly": default_schedule().model_dump()}
    )
    exception = client.put("/api/rooms/missing/exceptions/2027-03-18", json={"intervals": []})
    delete = client.delete("/api/rooms/missing/exceptions/2027-03-18")
    assert schedule.status_code == 404
    assert exception.status_code == 404
    assert delete.status_code == 404
    assert schedule.json()["error"]["code"] == "room_not_found"
    assert exception.json()["error"]["field"] is None
    assert delete.json()["error"]["field"] is None
    assert client.put("/api/rooms/missing/schedule", json={"weekly": {}}).status_code == 422


def test_repeated_unknown_top_level_field_reports_its_own_name(client: TestClient) -> None:
    response = client.put(
        "/api/rooms/andes/exceptions/2027-03-18",
        content='{"intervals":[],"extra":1,"extra":2}',
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_request"
    assert response.json()["error"]["field"] == "extra"
