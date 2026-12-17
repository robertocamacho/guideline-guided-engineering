"""Effect of room schedules and exceptions on availability and free intervals."""

from tests.support import assert_error, interval, week


def available(client, date, start, end, attendees="1"):
    response = client.get(
        "/api/availability",
        params={"date": date, "start": start, "end": end, "attendees": attendees},
    )
    return response


def ids(response):
    return [room["id"] for room in response.json()["rooms"]]


def free(client, room_id, date):
    return client.get(f"/api/rooms/{room_id}/free-intervals", params={"date": date})


def test_free_intervals_follow_split_openings_and_subtract_bookings(client):
    # Monday 2027-03-15: titicaca opens 07-12 and 13-19 and has a booking 14-16.
    response = free(client, "titicaca", "2027-03-15")

    assert response.json()["intervals"] == [
        interval("07:00", "12:00"),
        interval("13:00", "14:00"),
        interval("16:00", "19:00"),
    ]


def test_booking_that_covers_a_whole_opening_interval_removes_it(client):
    client.put(
        "/api/rooms/andes/exceptions/2027-05-04",
        json={"intervals": [interval("08:00", "10:00"), interval("12:00", "14:00")]},
    )
    client.post(
        "/api/reservations",
        json={
            "room_id": "andes",
            "date": "2027-05-04",
            "start": "08:00",
            "end": "10:00",
            "title": "Morning",
            "attendees": 2,
        },
    )

    assert free(client, "andes", "2027-05-04").json()["intervals"] == [interval("12:00", "14:00")]


def test_room_closed_on_the_weekday_has_no_free_intervals(client):
    assert free(client, "atacama", "2027-03-20").json()["intervals"] == []


def test_room_closed_by_an_exception_has_no_free_intervals(client):
    assert free(client, "andes", "2027-03-17").json()["intervals"] == []


def test_touching_opening_intervals_of_an_exception_give_one_merged_free_interval(client):
    assert free(client, "titicaca", "2027-03-19").json()["intervals"] == [
        interval("10:00", "15:00")
    ]


def test_free_intervals_do_not_extend_beyond_a_saturday_opening(client):
    assert free(client, "titicaca", "2027-03-20").json()["intervals"] == [
        interval("09:00", "13:00")
    ]


def test_unknown_room_has_no_free_intervals_but_an_error(client):
    assert_error(free(client, "nowhere", "2027-03-15"), 404, "room_not_found", None)


def test_availability_requires_the_room_to_be_open_for_the_whole_interval(client):
    # Monday: andes/huascaran 08-20 (huascaran booked), atacama 08-18, titicaca 07-12 and 13-19.
    assert ids(available(client, "2027-03-22", "07:00", "08:00")) == ["titicaca"]
    assert ids(available(client, "2027-03-22", "07:45", "08:15")) == ["titicaca"]
    assert ids(available(client, "2027-03-22", "17:30", "18:30")) == [
        "andes",
        "huascaran",
        "titicaca",
    ]
    assert ids(available(client, "2027-03-22", "11:30", "13:30")) == [
        "andes",
        "atacama",
        "huascaran",
    ]


def test_availability_accepts_an_interval_spanning_touching_openings(client):
    assert ids(available(client, "2027-03-19", "11:00", "13:00")) == [
        "andes",
        "atacama",
        "huascaran",
        "titicaca",
    ]


def test_availability_excludes_rooms_closed_on_the_date(client):
    assert ids(available(client, "2027-03-17", "09:00", "10:00")) == [
        "atacama",
        "huascaran",
        "titicaca",
    ]
    assert ids(available(client, "2027-03-21", "09:00", "10:00")) == ["andes", "huascaran"]


def test_availability_window_accepts_06_00_and_22_00_and_returns_no_room_when_none_is_open(client):
    early = available(client, "2027-03-22", "06:00", "06:30")
    late = available(client, "2027-03-22", "21:30", "22:00")

    assert early.status_code == 200
    assert early.json()["rooms"] == []
    assert late.status_code == 200
    assert late.json()["rooms"] == []


def test_availability_window_rejects_times_outside_06_00_to_22_00(client):
    assert_error(
        available(client, "2027-03-22", "05:45", "06:30"), 422, "outside_opening_hours", "start"
    )
    assert_error(
        available(client, "2027-03-22", "21:45", "22:15"), 422, "outside_opening_hours", "end"
    )


def test_availability_still_enforces_the_duration_rules(client):
    assert available(client, "2027-03-22", "08:00", "12:15").status_code == 422
    assert available(client, "2027-03-22", "07:00", "11:00").status_code == 200


def test_availability_reflects_a_schedule_change(client):
    client.put(
        "/api/rooms/andes/schedule", json={"weekly": week(tuesday=[interval("12:00", "20:00")])}
    )

    assert "andes" not in ids(available(client, "2027-03-23", "09:00", "10:00"))
    assert "andes" in ids(available(client, "2027-03-23", "12:00", "13:00"))
