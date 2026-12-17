import pytest

from tests.support import assert_error, booking


def free(client, room_id, date):
    return client.get(f"/api/rooms/{room_id}/free-intervals", params={"date": date})


def test_free_intervals_are_the_gaps_around_active_reservations(client):
    response = free(client, "andes", "2027-03-15")

    assert response.status_code == 200
    assert response.json() == {
        "room_id": "andes",
        "date": "2027-03-15",
        "intervals": [
            {"start": "08:00", "end": "09:00"},
            {"start": "10:00", "end": "10:30"},
            {"start": "11:30", "end": "20:00"},
        ],
    }


def test_cancelled_reservation_leaves_its_time_free_and_merged(client):
    intervals = free(client, "andes", "2027-03-15").json()["intervals"]

    assert {"start": "11:30", "end": "20:00"} in intervals


def test_untouched_day_is_one_interval_over_the_opening_hours(client):
    assert free(client, "andes", "2027-05-01").json()["intervals"] == [
        {"start": "08:00", "end": "20:00"}
    ]


def test_fully_booked_day_returns_an_empty_list(client):
    assert free(client, "huascaran", "2027-03-15").json()["intervals"] == []


def test_adjacent_free_time_after_cancellation_is_merged(client):
    client.post("/api/reservations/r-002/cancel")

    intervals = free(client, "andes", "2027-03-15").json()["intervals"]

    assert intervals == [{"start": "08:00", "end": "09:00"}, {"start": "10:00", "end": "20:00"}]


def test_new_booking_splits_a_free_interval(client):
    client.post("/api/reservations", json=booking(start="12:00", end="13:00"))

    intervals = free(client, "andes", "2027-04-01").json()["intervals"]

    assert intervals == [{"start": "08:00", "end": "12:00"}, {"start": "13:00", "end": "20:00"}]


def test_unknown_room_is_404_with_null_field(client):
    assert_error(free(client, "nowhere", "2027-03-15"), 404, "room_not_found", None)


@pytest.mark.parametrize("date", ["", "2027-13-01", "tomorrow", "2027-03-15T00:00"])
def test_invalid_date_is_rejected(client, date):
    assert_error(free(client, "andes", date), 422, "invalid_request", "date")


def test_missing_unknown_and_repeated_parameters_are_rejected(client):
    assert_error(client.get("/api/rooms/andes/free-intervals"), 422, "invalid_request", "date")
    assert_error(
        client.get("/api/rooms/andes/free-intervals?date=2027-03-15&x=1"),
        422,
        "invalid_request",
        "x",
    )
    assert_error(
        client.get("/api/rooms/andes/free-intervals?date=2027-03-15&date=2027-03-16"),
        422,
        "invalid_request",
        "date",
    )
