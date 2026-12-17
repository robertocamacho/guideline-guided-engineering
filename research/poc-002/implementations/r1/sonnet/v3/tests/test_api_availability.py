import pytest

from tests.support import assert_error

BASE = {"date": "2027-03-15", "start": "09:00", "end": "10:00", "attendees": "1"}


def find(client, **overrides):
    return client.get("/api/availability", params={**BASE, **overrides})


def ids(response):
    return [room["id"] for room in response.json()["rooms"]]


def test_available_rooms_exclude_overlapping_active_reservations(client):
    response = find(client, attendees="2")

    assert response.status_code == 200
    assert response.json()["date"] == "2027-03-15"
    assert (response.json()["start"], response.json()["end"]) == ("09:00", "10:00")
    assert response.json()["attendees"] == 2
    assert ids(response) == ["titicaca"]


def test_response_rooms_have_exact_room_fields(client):
    room = find(client, attendees="2").json()["rooms"][0]

    assert room == {"id": "titicaca", "name": "Titicaca", "capacity": 12}


def test_rooms_below_the_attendee_count_are_excluded(client):
    assert ids(find(client, date="2027-03-22", attendees="9")) == ["huascaran", "titicaca"]
    assert ids(find(client, date="2027-03-22", attendees="20")) == ["huascaran"]
    assert ids(find(client, date="2027-03-22", attendees="21")) == []


def test_room_with_exactly_the_requested_capacity_is_included(client):
    assert ids(find(client, date="2027-03-22", attendees="4")) == [
        "andes",
        "atacama",
        "huascaran",
        "titicaca",
    ]


def test_cancelled_reservation_does_not_block_its_room(client):
    response = find(client, start="13:00", end="14:00")

    assert "andes" in ids(response)


def test_adjacent_reservation_does_not_block(client):
    assert "andes" in ids(find(client, start="10:00", end="10:30"))
    assert "andes" in ids(find(client, start="08:00", end="09:00"))


def test_one_quarter_hour_of_overlap_blocks(client):
    assert "andes" not in ids(find(client, start="08:00", end="09:15"))
    assert "andes" not in ids(find(client, start="09:45", end="10:30"))


def test_interval_enclosing_a_reservation_blocks(client):
    assert "andes" not in ids(find(client, start="08:00", end="12:00"))


def test_other_dates_are_unaffected(client):
    assert ids(find(client, date="2027-03-16")) == [
        "andes",
        "atacama",
        "huascaran",
        "titicaca",
    ]


def test_new_booking_removes_room_and_cancellation_restores_it(client):
    created = client.post(
        "/api/reservations",
        json={
            "room_id": "atacama",
            "date": "2027-04-02",
            "start": "09:00",
            "end": "10:00",
            "title": "T",
            "attendees": 2,
        },
    ).json()
    query = {"date": "2027-04-02", "attendees": "1"}

    assert "atacama" not in ids(find(client, **query))
    client.post(f"/api/reservations/{created['id']}/cancel")
    assert "atacama" in ids(find(client, **query))


@pytest.mark.parametrize("name", ["date", "start", "end", "attendees"])
def test_missing_parameter_is_invalid_request_naming_it(client, name):
    params = {key: value for key, value in BASE.items() if key != name}

    assert_error(client.get("/api/availability", params=params), 422, "invalid_request", name)


@pytest.mark.parametrize(
    ("overrides", "field"),
    [
        ({"date": ""}, "date"),
        ({"date": "2027-02-29"}, "date"),
        ({"date": "2100-01-01"}, "date"),
        ({"start": "9:00"}, "start"),
        ({"start": "09:10"}, "start"),
        ({"end": "24:00"}, "end"),
        ({"attendees": "0"}, "attendees"),
        ({"attendees": "two"}, "attendees"),
        ({"start": "10:00", "end": "09:00"}, "end"),
        ({"start": "10:00", "end": "10:00"}, "end"),
    ],
)
def test_malformed_parameters_are_invalid_request(client, overrides, field):
    assert_error(find(client, **overrides), 422, "invalid_request", field)


def test_unknown_and_repeated_parameters_are_invalid_request(client):
    assert_error(
        client.get("/api/availability", params={**BASE, "room": "x"}),
        422,
        "invalid_request",
        "room",
    )
    repeated = "/api/availability?date=2027-03-15&start=09:00&start=09:15&end=10:00&attendees=1"
    assert_error(client.get(repeated), 422, "invalid_request", "start")


@pytest.mark.parametrize(
    "overrides",
    [
        {"start": "05:45", "end": "07:00"},
        {"start": "21:00", "end": "22:15"},
        {"start": "08:00", "end": "12:15"},
        {"start": "23:00", "end": "23:45"},
    ],
)
def test_interval_outside_opening_hours_or_duration_is_rejected(client, overrides):
    response = find(client, **overrides)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "outside_opening_hours"
    assert response.json()["error"]["field"] in {"start", "end"}


@pytest.mark.parametrize(
    "overrides",
    [
        {"start": "08:00", "end": "08:15"},
        {"start": "19:45", "end": "20:00"},
        {"start": "08:00", "end": "12:00"},
        {"start": "16:00", "end": "20:00"},
    ],
)
def test_interval_at_opening_and_duration_limits_is_accepted(client, overrides):
    assert find(client, **overrides).status_code == 200


def test_invalid_request_takes_precedence_over_opening_hours(client):
    response = find(client, start="22:00", end="21:00", attendees="x")

    assert response.json()["error"]["code"] == "invalid_request"


def test_availability_read_is_repeatable_and_post_is_not_allowed(client):
    assert find(client).json() == find(client).json()
    assert_error(client.post("/api/availability", json={}), 405, "method_not_allowed", None)
