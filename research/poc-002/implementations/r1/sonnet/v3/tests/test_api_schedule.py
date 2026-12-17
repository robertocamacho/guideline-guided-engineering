import pytest

from tests.support import assert_error, booking, interval, week


def get_schedule(client, room_id):
    return client.get(f"/api/rooms/{room_id}/schedule")


def put_schedule(client, room_id, weekly):
    return client.put(f"/api/rooms/{room_id}/schedule", json={"weekly": weekly})


def test_room_without_configuration_has_the_default_schedule(client):
    response = get_schedule(client, "andes")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {"room_id": "andes", "weekly": week()}


def test_newly_registered_room_has_the_default_schedule(client):
    client.post("/api/rooms", json={"id": "fresh", "name": "Fresh", "capacity": 3})

    assert get_schedule(client, "fresh").json() == {"room_id": "fresh", "weekly": week()}


def test_seeded_schedule_is_returned_with_all_seven_weekdays(client):
    weekly = get_schedule(client, "titicaca").json()["weekly"]

    assert weekly["monday"] == [interval("07:00", "12:00"), interval("13:00", "19:00")]
    assert weekly["saturday"] == [interval("09:00", "13:00")]
    assert weekly["sunday"] == []
    assert len(weekly) == 7


def test_schedule_of_an_unknown_room_is_not_found(client):
    assert_error(get_schedule(client, "nowhere"), 404, "room_not_found", None)
    assert_error(put_schedule(client, "nowhere", week()), 404, "room_not_found", None)


def test_put_stores_and_returns_the_schedule_as_given(client):
    weekly = week(
        monday=[interval("08:00", "12:00"), interval("12:00", "14:00")],
        tuesday=[],
        saturday=[interval("06:00", "22:00")],
    )

    response = put_schedule(client, "andes", weekly)

    assert response.status_code == 200
    assert response.json() == {"room_id": "andes", "weekly": weekly}
    assert get_schedule(client, "andes").json() == {"room_id": "andes", "weekly": weekly}


def test_put_replaces_the_previous_schedule_and_is_idempotent(client):
    put_schedule(client, "andes", week(monday=[]))
    second = put_schedule(client, "andes", week(friday=[]))
    again = put_schedule(client, "andes", week(friday=[]))

    assert second.json() == again.json() == get_schedule(client, "andes").json()
    assert get_schedule(client, "andes").json()["weekly"]["monday"] == [interval("08:00", "20:00")]


def test_schedules_of_other_rooms_are_not_affected(client):
    put_schedule(client, "andes", week(monday=[]))

    assert get_schedule(client, "huascaran").json()["weekly"] == week()


INVALID_WEEKLY: dict[str, object] = {
    "missing weekday": {k: v for k, v in week().items() if k != "sunday"},
    "unknown weekday": {**week(), "funday": []},
    "weekdays in capitals": {**{k.capitalize(): v for k, v in week().items()}},
    "weekly not an object": [],
    "weekday not a list": week(monday="08:00-12:00"),
    "interval not an object": week(monday=["08:00-12:00"]),
    "interval with extra key": week(monday=[{"start": "08:00", "end": "09:00", "x": 1}]),
    "interval without end": week(monday=[{"start": "08:00"}]),
    "time not a string": week(monday=[{"start": 800, "end": "09:00"}]),
    "time malformed": week(monday=[interval("8:00", "09:00")]),
    "time not on a quarter hour": week(monday=[interval("08:10", "09:00")]),
    "start equal to end": week(monday=[interval("09:00", "09:00")]),
    "start after end": week(monday=[interval("10:00", "09:00")]),
    "unordered": week(monday=[interval("13:00", "14:00"), interval("08:00", "09:00")]),
    "overlapping": week(monday=[interval("08:00", "10:00"), interval("09:45", "12:00")]),
    "starts before 06:00": week(monday=[interval("05:45", "09:00")]),
    "ends after 22:00": week(monday=[interval("20:00", "22:15")]),
}


@pytest.mark.parametrize("weekly", list(INVALID_WEEKLY.values()), ids=list(INVALID_WEEKLY))
def test_invalid_schedule_is_rejected_on_field_weekly_and_stores_nothing(client, weekly):
    response = put_schedule(client, "andes", weekly)

    assert_error(response, 422, "invalid_request", "weekly")
    assert get_schedule(client, "andes").json()["weekly"] == week()


def test_missing_or_unknown_top_level_field_is_invalid(client):
    assert_error(client.put("/api/rooms/andes/schedule", json={}), 422, "invalid_request", "weekly")
    assert_error(
        client.put("/api/rooms/andes/schedule", json={"weekly": week(), "x": 1}),
        422,
        "invalid_request",
        "x",
    )
    assert_error(
        client.put("/api/rooms/andes/schedule", content=b"{"), 422, "invalid_request", None
    )


def test_validation_precedes_the_unknown_room(client):
    assert_error(put_schedule(client, "nowhere", {"monday": []}), 422, "invalid_request", "weekly")


def test_boundary_intervals_at_06_00_and_22_00_are_accepted(client):
    weekly = week(wednesday=[interval("06:00", "06:15"), interval("21:45", "22:00")])

    assert put_schedule(client, "andes", weekly).status_code == 200


def test_booking_follows_the_room_schedule_of_its_weekday(client):
    put_schedule(client, "andes", week(tuesday=[interval("10:00", "12:00")]))

    early = client.post(
        "/api/reservations", json=booking(date="2027-04-06", start="09:00", end="10:30")
    )
    late = client.post(
        "/api/reservations", json=booking(date="2027-04-06", start="11:00", end="12:15")
    )
    inside = client.post(
        "/api/reservations", json=booking(date="2027-04-06", start="10:00", end="11:00")
    )
    other_day = client.post(
        "/api/reservations", json=booking(date="2027-04-07", start="08:00", end="09:00")
    )

    assert_error(early, 422, "outside_opening_hours", "start")
    assert_error(late, 422, "outside_opening_hours", "end")
    assert inside.status_code == 201
    assert other_day.status_code == 201


def test_booking_may_span_touching_opening_intervals_but_not_a_gap(client):
    put_schedule(
        client,
        "andes",
        week(
            tuesday=[
                interval("08:00", "12:00"),
                interval("12:00", "14:00"),
                interval("15:00", "18:00"),
            ]
        ),
    )

    across_touch = client.post(
        "/api/reservations", json=booking(date="2027-04-06", start="11:00", end="13:00")
    )
    across_gap = client.post(
        "/api/reservations", json=booking(date="2027-04-06", start="13:30", end="15:30")
    )

    assert across_touch.status_code == 201
    assert across_gap.status_code == 422
    assert across_gap.json()["error"]["code"] == "outside_opening_hours"


def test_closed_weekday_rejects_every_booking(client):
    put_schedule(client, "andes", week(tuesday=[]))

    response = client.post("/api/reservations", json=booking(date="2027-04-06"))

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "outside_opening_hours"


def test_schedule_change_that_strands_an_active_reservation_is_rejected_and_stores_nothing(client):
    response = put_schedule(client, "andes", week(monday=[interval("10:00", "20:00")]))

    assert_error(response, 409, "opening_conflict", None)
    assert get_schedule(client, "andes").json()["weekly"] == week()


def test_schedule_change_ignores_cancelled_reservations(client):
    # Andes has cancelled r-005 at 13:00-14:00 and active r-001/r-002 until 11:30 on 2027-03-15.
    response = put_schedule(client, "andes", week(monday=[interval("08:00", "12:00")]))

    assert response.status_code == 200


def test_schedule_change_that_keeps_every_active_reservation_inside_is_accepted(client):
    weekly = week(monday=[interval("09:00", "10:00"), interval("10:00", "11:30")])

    assert put_schedule(client, "andes", weekly).status_code == 200


def test_schedule_change_conflicts_with_a_reservation_on_a_later_date(client):
    client.post("/api/reservations", json=booking(date="2027-08-03", start="19:00", end="20:00"))

    response = put_schedule(client, "andes", week(tuesday=[interval("08:00", "19:45")]))

    assert_error(response, 409, "opening_conflict", None)


def test_schedule_change_does_not_consider_a_date_covered_by_an_exception(client):
    client.put(
        "/api/rooms/andes/exceptions/2027-08-03", json={"intervals": [interval("07:00", "21:00")]}
    )
    client.post("/api/reservations", json=booking(date="2027-08-03", start="20:00", end="21:00"))

    response = put_schedule(client, "andes", week(tuesday=[interval("09:00", "10:00")]))

    assert response.status_code == 200
