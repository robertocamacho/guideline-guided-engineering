from concurrent.futures import ThreadPoolExecutor

import pytest

from tests.support import assert_error, booking


def patch(client, reservation_id, **changes):
    return client.patch(f"/api/reservations/{reservation_id}", json=changes)


def stored(client, reservation_id):
    return client.get(f"/api/reservations/{reservation_id}").json()


# Seed: r-001 andes 2027-03-15 09:00-10:00 (6 attendees, "Weekly sync"), r-002 andes 10:30-11:30,
# r-005 andes 13:00-14:00 cancelled, r-004 titicaca 14:00-16:00, r-006..8 huascaran all day.


def test_changing_start_and_end_returns_the_reservation_with_new_values(client):
    response = patch(client, "r-001", start="09:15", end="10:15")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {
        "id": "r-001",
        "room_id": "andes",
        "date": "2027-03-15",
        "start": "09:15",
        "end": "10:15",
        "title": "Weekly sync",
        "attendees": 6,
        "status": "active",
    }
    assert stored(client, "r-001") == response.json()


def test_changing_only_the_end_keeps_the_start(client):
    assert patch(client, "r-001", end="10:15").json()["start"] == "09:00"


def test_changing_only_the_start_keeps_the_end(client):
    assert patch(client, "r-001", start="09:30").json()["end"] == "10:00"


def test_changing_the_date_moves_the_reservation(client):
    response = patch(client, "r-001", date="2027-03-16")

    assert response.json()["date"] == "2027-03-16"
    assert (
        client.get("/api/reservations", params={"date": "2027-03-15"}).json()["reservations"][0][
            "id"
        ]
        != "r-001"
    )
    assert stored(client, "r-001")["date"] == "2027-03-16"


def test_changing_the_room_and_attendees_together(client):
    response = patch(client, "r-001", room_id="titicaca", attendees=10)

    assert response.status_code == 200
    assert (response.json()["room_id"], response.json()["attendees"]) == ("titicaca", 10)


def test_changing_every_field_at_once(client):
    response = patch(
        client,
        "r-001",
        room_id="huascaran",
        date="2027-04-01",
        start="10:00",
        end="12:00",
        attendees=15,
    )

    assert response.json() == {
        "id": "r-001",
        "room_id": "huascaran",
        "date": "2027-04-01",
        "start": "10:00",
        "end": "12:00",
        "title": "Weekly sync",
        "attendees": 15,
        "status": "active",
    }


def test_a_reservation_never_conflicts_with_its_own_previous_time(client):
    assert patch(client, "r-001", start="09:30", end="10:00").status_code == 200
    assert patch(client, "r-001", start="09:00", end="10:00").status_code == 200
    assert patch(client, "r-001", attendees=6).status_code == 200


def test_moving_next_to_another_reservation_is_allowed(client):
    assert patch(client, "r-001", start="09:30", end="10:30").status_code == 200


def test_moving_into_a_cancelled_reservation_is_allowed(client):
    assert patch(client, "r-001", start="13:00", end="14:00").status_code == 200


def test_moving_onto_another_active_reservation_conflicts_and_changes_nothing(client):
    before = stored(client, "r-001")

    response = patch(client, "r-001", start="10:00", end="11:00")

    assert_error(response, 409, "reservation_conflict", None)
    assert stored(client, "r-001") == before


def test_moving_to_another_room_that_is_busy_conflicts(client):
    assert_error(patch(client, "r-001", room_id="huascaran"), 409, "reservation_conflict", None)


def test_the_slot_left_behind_becomes_available_to_others(client):
    patch(client, "r-001", date="2027-03-16")

    response = client.post(
        "/api/reservations", json=booking(date="2027-03-15", start="09:00", end="10:00")
    )

    assert response.status_code == 201


def test_a_cancelled_reservation_cannot_be_rescheduled(client):
    before = stored(client, "r-005")

    response = patch(client, "r-005", start="14:00", end="15:00")

    assert_error(response, 409, "reservation_cancelled", None)
    assert stored(client, "r-005") == before


def test_unknown_reservation_is_not_found(client):
    assert_error(patch(client, "r-999", start="09:00"), 404, "reservation_not_found", None)


def test_unknown_room_in_the_body_is_not_found_on_room_id(client):
    assert_error(patch(client, "r-001", room_id="nowhere"), 404, "room_not_found", "room_id")


def test_attendees_above_the_capacity_of_the_new_room_are_rejected(client):
    before = stored(client, "r-006")

    response = patch(client, "r-006", room_id="andes", date="2027-04-01")

    assert_error(response, 422, "capacity_exceeded", "attendees")
    assert stored(client, "r-006") == before


def test_attendees_equal_to_capacity_are_accepted_and_one_more_is_not(client):
    assert patch(client, "r-001", attendees=8).status_code == 200
    assert_error(patch(client, "r-001", attendees=9), 422, "capacity_exceeded", "attendees")


@pytest.mark.parametrize(
    "changes",
    [{"start": "07:45"}, {"end": "20:15"}, {"start": "08:00", "end": "12:15"}],
)
def test_result_outside_opening_hours_or_duration_is_rejected_and_changes_nothing(client, changes):
    before = stored(client, "r-001")

    response = patch(client, "r-001", **changes)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "outside_opening_hours"
    assert stored(client, "r-001") == before


def test_shortest_and_longest_allowed_durations_are_accepted(client):
    assert patch(client, "r-001", start="09:45", end="10:00").status_code == 200
    assert patch(client, "r-001", date="2027-04-01", start="08:00", end="12:00").status_code == 200


def test_result_must_lie_within_the_opening_of_the_new_room_and_date(client):
    before = stored(client, "r-003")

    on_closed_saturday = patch(client, "r-003", date="2027-03-20")
    after_atacama_closes = patch(client, "r-003", start="18:00", end="18:30")
    on_closed_exception_day = patch(client, "r-001", date="2027-03-17")

    assert_error(on_closed_saturday, 422, "outside_opening_hours", "start")
    assert_error(after_atacama_closes, 422, "outside_opening_hours", "start")
    assert_error(on_closed_exception_day, 422, "outside_opening_hours", "start")
    assert stored(client, "r-003") == before


def test_result_may_span_touching_opening_intervals_of_an_exception(client):
    response = patch(client, "r-004", date="2027-03-19", start="11:00", end="13:00")

    assert response.status_code == 200


def test_result_may_not_span_the_gap_between_two_openings(client):
    assert_error(
        patch(client, "r-004", start="11:30", end="13:30"), 422, "outside_opening_hours", "end"
    )


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({}, None),
        ({"title": "New"}, "title"),
        ({"status": "cancelled"}, "status"),
        ({"id": "r-009"}, "id"),
        ({"room_id": None}, "room_id"),
        ({"room_id": ""}, "room_id"),
        ({"room_id": 5}, "room_id"),
        ({"date": "2027-02-30"}, "date"),
        ({"date": "2100-01-01"}, "date"),
        ({"start": "9:00"}, "start"),
        ({"start": "09:05"}, "start"),
        ({"end": "24:00"}, "end"),
        ({"start": "10:00", "end": "10:00"}, "end"),
        ({"start": "11:00", "end": "10:00"}, "end"),
        ({"attendees": 0}, "attendees"),
        ({"attendees": True}, "attendees"),
        ({"attendees": "3"}, "attendees"),
        ({"attendees": 2.0}, "attendees"),
    ],
)
def test_invalid_body_is_rejected_and_changes_nothing(client, changes, field):
    before = stored(client, "r-001")

    response = patch(client, "r-001", **changes)

    assert_error(response, 422, "invalid_request", field)
    assert stored(client, "r-001") == before


@pytest.mark.parametrize(
    "content", [b"", b"{", b"[]", b'"x"', b'{"start": "09:00", "start": "09:15"}']
)
def test_malformed_json_body_is_rejected(client, content):
    response = client.patch("/api/reservations/r-001", content=content)

    assert_error(response, 422, "invalid_request", None)


def test_new_start_not_before_the_unchanged_end_is_rejected_on_end(client):
    assert_error(patch(client, "r-001", start="10:00"), 422, "invalid_request", "end")
    assert_error(patch(client, "r-001", end="09:00"), 422, "invalid_request", "end")


def test_invalid_body_is_reported_before_a_missing_reservation(client):
    assert_error(patch(client, "r-999"), 422, "invalid_request", None)


def test_rescheduling_with_a_foreign_origin_is_rejected_and_changes_nothing(client):
    before = stored(client, "r-001")

    response = client.patch(
        "/api/reservations/r-001",
        json={"start": "09:15"},
        headers={"Origin": "http://evil.example"},
    )

    assert_error(response, 403, "foreign_origin", None)
    assert stored(client, "r-001") == before


def test_concurrent_moves_into_the_same_slot_leave_one_active_reservation_there(client):
    client.post("/api/reservations", json=booking(date="2027-06-01", start="09:00", end="10:00"))
    client.post("/api/reservations", json=booking(date="2027-06-02", start="09:00", end="10:00"))
    client.post("/api/reservations", json=booking(date="2027-06-03", start="09:00", end="10:00"))

    def move(reservation_id):
        return patch(client, reservation_id, date="2027-06-04")

    with ThreadPoolExecutor(max_workers=3) as pool:
        statuses = sorted(r.status_code for r in pool.map(move, ["r-010", "r-011", "r-012"]))

    assert statuses == [200, 409, 409]
    on_target = client.get("/api/reservations", params={"date": "2027-06-04"}).json()
    assert len(on_target["reservations"]) == 1
