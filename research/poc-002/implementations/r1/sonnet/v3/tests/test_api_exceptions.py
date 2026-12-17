import pytest

from tests.support import assert_error, booking, interval


def put_exception(client, room_id, date, intervals):
    return client.put(f"/api/rooms/{room_id}/exceptions/{date}", json={"intervals": intervals})


def list_exceptions(client, room_id):
    return client.get(f"/api/rooms/{room_id}/exceptions")


def test_room_without_exceptions_lists_none(client):
    response = list_exceptions(client, "huascaran")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {"room_id": "huascaran", "exceptions": []}


def test_seeded_exceptions_are_listed(client):
    assert list_exceptions(client, "andes").json() == {
        "room_id": "andes",
        "exceptions": [{"date": "2027-03-17", "intervals": []}],
    }
    assert list_exceptions(client, "titicaca").json()["exceptions"] == [
        {
            "date": "2027-03-19",
            "intervals": [interval("10:00", "12:00"), interval("12:00", "15:00")],
        }
    ]


def test_unknown_room_is_not_found_for_every_exception_request(client):
    assert_error(list_exceptions(client, "nowhere"), 404, "room_not_found", None)
    assert_error(put_exception(client, "nowhere", "2027-05-01", []), 404, "room_not_found", None)
    assert_error(
        client.delete("/api/rooms/nowhere/exceptions/2027-05-01"), 404, "room_not_found", None
    )


def test_put_creates_an_exception_and_lists_them_sorted_by_date(client):
    late = put_exception(client, "huascaran", "2027-09-02", [interval("09:00", "12:00")])
    early = put_exception(client, "huascaran", "2027-05-01", [])

    assert late.status_code == 200
    assert late.json() == {"date": "2027-09-02", "intervals": [interval("09:00", "12:00")]}
    assert early.json() == {"date": "2027-05-01", "intervals": []}
    assert [e["date"] for e in list_exceptions(client, "huascaran").json()["exceptions"]] == [
        "2027-05-01",
        "2027-09-02",
    ]


def test_put_replaces_an_existing_exception_of_the_same_date(client):
    put_exception(client, "huascaran", "2027-05-01", [interval("09:00", "12:00")])
    put_exception(client, "huascaran", "2027-05-01", [interval("10:00", "11:00")])

    assert list_exceptions(client, "huascaran").json()["exceptions"] == [
        {"date": "2027-05-01", "intervals": [interval("10:00", "11:00")]}
    ]


@pytest.mark.parametrize("date", ["2027-02-30", "2027-5-1", "tomorrow", "2100-01-01", "1999-12-31"])
def test_malformed_exception_date_is_rejected_on_field_date(client, date):
    assert_error(put_exception(client, "andes", date, []), 422, "invalid_request", "date")
    assert_error(
        client.delete(f"/api/rooms/andes/exceptions/{date}"), 422, "invalid_request", "date"
    )


INVALID_INTERVALS = {
    "not a list": "08:00-12:00",
    "interval not an object": ["08:00-12:00"],
    "time malformed": [interval("8:00", "09:00")],
    "time off the quarter hour": [interval("08:05", "09:00")],
    "start after end": [interval("10:00", "09:00")],
    "start equal to end": [interval("10:00", "10:00")],
    "unordered": [interval("13:00", "14:00"), interval("08:00", "09:00")],
    "overlapping": [interval("08:00", "10:00"), interval("09:45", "12:00")],
    "before 06:00": [interval("05:45", "08:00")],
    "after 22:00": [interval("21:00", "22:15")],
}


@pytest.mark.parametrize("intervals", list(INVALID_INTERVALS.values()), ids=list(INVALID_INTERVALS))
def test_invalid_intervals_are_rejected_on_field_intervals_and_store_nothing(client, intervals):
    response = put_exception(client, "huascaran", "2027-05-01", intervals)

    assert_error(response, 422, "invalid_request", "intervals")
    assert list_exceptions(client, "huascaran").json()["exceptions"] == []


def test_body_without_intervals_or_with_unknown_field_is_invalid(client):
    assert_error(
        client.put("/api/rooms/andes/exceptions/2027-05-01", json={}),
        422,
        "invalid_request",
        "intervals",
    )
    assert_error(
        client.put("/api/rooms/andes/exceptions/2027-05-01", json={"intervals": [], "x": 1}),
        422,
        "invalid_request",
        "x",
    )


def test_delete_removes_the_exception_with_an_empty_204(client):
    response = client.delete("/api/rooms/andes/exceptions/2027-03-17")

    assert response.status_code == 204
    assert response.content == b""
    assert list_exceptions(client, "andes").json()["exceptions"] == []


def test_deleting_an_unknown_exception_is_not_found_and_repeatable(client):
    client.delete("/api/rooms/andes/exceptions/2027-03-17")

    first = client.delete("/api/rooms/andes/exceptions/2027-03-17")
    never_existed = client.delete("/api/rooms/andes/exceptions/2027-12-12")

    assert_error(first, 404, "exception_not_found", None)
    assert_error(never_existed, 404, "exception_not_found", None)


def test_deleted_exception_restores_the_weekly_schedule_for_bookings(client):
    closed = client.post("/api/reservations", json=booking(date="2027-03-17"))
    client.delete("/api/rooms/andes/exceptions/2027-03-17")
    reopened = client.post("/api/reservations", json=booking(date="2027-03-17"))

    assert closed.status_code == 422
    assert reopened.status_code == 201


def test_exception_overrides_the_weekly_schedule_of_its_date_only(client):
    put_exception(client, "andes", "2027-04-06", [interval("10:00", "12:00")])

    on_date = client.post(
        "/api/reservations", json=booking(date="2027-04-06", start="08:00", end="09:00")
    )
    next_week = client.post(
        "/api/reservations", json=booking(date="2027-04-13", start="08:00", end="09:00")
    )

    assert on_date.status_code == 422
    assert next_week.status_code == 201


def test_exception_can_open_a_room_that_is_closed_that_weekday(client):
    saturday = "2027-03-20"
    closed = client.post(
        "/api/reservations", json=booking(room_id="atacama", date=saturday, attendees=2)
    )
    put_exception(client, "atacama", saturday, [interval("09:00", "11:00")])
    opened = client.post(
        "/api/reservations", json=booking(room_id="atacama", date=saturday, attendees=2)
    )

    assert closed.status_code == 422
    assert opened.status_code == 201


def test_exception_that_strands_an_active_reservation_is_rejected_and_stores_nothing(client):
    closing = put_exception(client, "andes", "2027-03-15", [])
    shrinking = put_exception(client, "andes", "2027-03-15", [interval("09:00", "10:00")])

    assert_error(closing, 409, "opening_conflict", None)
    assert_error(shrinking, 409, "opening_conflict", None)
    assert list_exceptions(client, "andes").json()["exceptions"] == [
        {"date": "2027-03-17", "intervals": []}
    ]


def test_exception_ignores_cancelled_reservations(client):
    # r-005 (cancelled) is andes 13:00-14:00; the active ones end at 11:30.
    response = put_exception(client, "andes", "2027-03-15", [interval("08:00", "12:00")])

    assert response.status_code == 200


def test_exception_covering_all_active_reservations_exactly_is_accepted(client):
    response = put_exception(
        client, "andes", "2027-03-15", [interval("09:00", "10:00"), interval("10:30", "11:30")]
    )

    assert response.status_code == 200


def test_deleting_an_exception_that_a_booking_relies_on_is_rejected_and_keeps_it(client):
    put_exception(client, "andes", "2027-04-06", [interval("06:00", "08:00")])
    booked = client.post(
        "/api/reservations", json=booking(date="2027-04-06", start="06:30", end="07:30")
    )

    response = client.delete("/api/rooms/andes/exceptions/2027-04-06")

    assert booked.status_code == 201
    assert_error(response, 409, "opening_conflict", None)
    assert list_exceptions(client, "andes").json()["exceptions"][-1]["date"] == "2027-04-06"
