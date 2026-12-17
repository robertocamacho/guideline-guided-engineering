import pytest

from meeting_rooms import parsing
from meeting_rooms.domain import Interval
from meeting_rooms.errors import AppError, ErrorCode


def invalid(call, *args):
    with pytest.raises(AppError) as error:
        call(*args)
    assert error.value.code is ErrorCode.INVALID_REQUEST
    assert error.value.message
    return error.value.field


AVAILABILITY = [("date", "2027-03-15"), ("start", "09:00"), ("end", "10:00"), ("attendees", "3")]


def test_availability_query_is_parsed_into_typed_values():
    query = parsing.parse_availability_query(AVAILABILITY)
    assert (query.day.isoformat(), query.interval, query.attendees) == (
        "2027-03-15",
        Interval(540, 600),
        3,
    )


@pytest.mark.parametrize("name", ["date", "start", "end", "attendees"])
def test_availability_requires_every_parameter(name):
    pairs = [pair for pair in AVAILABILITY if pair[0] != name]
    assert invalid(parsing.parse_availability_query, pairs) == name


def test_availability_rejects_repeated_parameter():
    assert invalid(parsing.parse_availability_query, [*AVAILABILITY, ("start", "09:15")]) == "start"


def test_availability_rejects_unknown_parameter():
    assert invalid(parsing.parse_availability_query, [*AVAILABILITY, ("room", "x")]) == "room"


def test_availability_rejects_empty_parameter():
    pairs = [("date", ""), *AVAILABILITY[1:]]
    assert invalid(parsing.parse_availability_query, pairs) == "date"


@pytest.mark.parametrize("value", ["0", "-1", "1.5", "abc", " 3", "+3", "٣", "1234567890"])
def test_availability_rejects_malformed_attendees(value):
    pairs = [*AVAILABILITY[:3], ("attendees", value)]
    assert invalid(parsing.parse_availability_query, pairs) == "attendees"


def test_availability_accepts_largest_allowed_attendee_count():
    pairs = [*AVAILABILITY[:3], ("attendees", "999999999")]
    assert parsing.parse_availability_query(pairs).attendees == 999_999_999


def test_start_equal_to_end_is_reported_on_end():
    pairs = [("date", "2027-03-15"), ("start", "09:00"), ("end", "09:00"), ("attendees", "1")]
    assert invalid(parsing.parse_availability_query, pairs) == "end"


def test_start_after_end_is_reported_on_end():
    pairs = [("date", "2027-03-15"), ("start", "10:00"), ("end", "09:00"), ("attendees", "1")]
    assert invalid(parsing.parse_availability_query, pairs) == "end"


def test_reservations_query_accepts_optional_room():
    query = parsing.parse_reservations_query([("date", "2027-03-15"), ("room_id", "andes")])
    assert query.room_id == "andes"


def test_reservations_query_without_room_has_no_room_filter():
    assert parsing.parse_reservations_query([("date", "2027-03-15")]).room_id is None


def test_reservations_query_rejects_empty_room():
    pairs = [("date", "2027-03-15"), ("room_id", "")]
    assert invalid(parsing.parse_reservations_query, pairs) == "room_id"


def test_day_query_rejects_invalid_calendar_date():
    assert invalid(parsing.parse_day_query, [("date", "2027-02-30")]) == "date"


ROOM = b'{"id": "andes-2", "name": "  Andes Two ", "capacity": 8}'


def test_new_room_is_parsed_and_name_trimmed():
    room = parsing.parse_new_room(ROOM)
    assert (room.id, room.name, room.capacity) == ("andes-2", "Andes Two", 8)


@pytest.mark.parametrize("body", [b"", b"{", b"[]", b"null", b'"x"', b"\xff\xfe", b'{"id": NaN}'])
def test_malformed_room_body_is_invalid_without_a_field(body):
    assert invalid(parsing.parse_new_room, body) is None


def test_duplicate_json_key_is_malformed():
    body = b'{"id": "ab", "id": "cd", "name": "N", "capacity": 1}'
    assert invalid(parsing.parse_new_room, body) is None


def test_room_body_rejects_unknown_field():
    body = b'{"id": "ab", "name": "N", "capacity": 1, "floor": 2}'
    assert invalid(parsing.parse_new_room, body) == "floor"


@pytest.mark.parametrize("name", ["id", "name", "capacity"])
def test_room_body_requires_every_field(name):
    fields = {"id": '"ab"', "name": '"N"', "capacity": "1"}
    del fields[name]
    body = ("{" + ",".join(f'"{k}": {v}' for k, v in fields.items()) + "}").encode()
    assert invalid(parsing.parse_new_room, body) == name


@pytest.mark.parametrize(
    "room_id",
    ["a", "A1", "-ab", "ab-", "a--b", "a_b", "a b", "x" * 33, "", "ab\\n", "ñandú"],
)
def test_room_id_must_follow_the_id_format(room_id):
    body = ('{"id": "%s", "name": "N", "capacity": 1}' % room_id).encode()  # noqa: UP031
    assert invalid(parsing.parse_new_room, body) == "id"


@pytest.mark.parametrize("room_id", ["ab", "a1", "1a", "andes-2", "a-b-c", "x" * 32])
def test_room_id_boundaries_are_accepted(room_id):
    body = ('{"id": "%s", "name": "N", "capacity": 1}' % room_id).encode()  # noqa: UP031
    assert parsing.parse_new_room(body).id == room_id


@pytest.mark.parametrize("name", ['""', '"   "', "null", "5", '"' + "x" * 81 + '"'])
def test_room_name_must_be_one_to_eighty_characters_after_trimming(name):
    body = ('{"id": "ab", "name": %s, "capacity": 1}' % name).encode()  # noqa: UP031
    assert invalid(parsing.parse_new_room, body) == "name"


def test_room_name_of_eighty_characters_after_trimming_is_accepted():
    body = ('{"id": "ab", "name": " %s ", "capacity": 1}' % ("x" * 80)).encode()  # noqa: UP031
    assert len(parsing.parse_new_room(body).name) == 80


@pytest.mark.parametrize("capacity", ["0", "201", "-1", "1.5", "1.0", '"5"', "true", "null", "1e2"])
def test_room_capacity_must_be_an_integer_between_1_and_200(capacity):
    body = ('{"id": "ab", "name": "N", "capacity": %s}' % capacity).encode()  # noqa: UP031
    assert invalid(parsing.parse_new_room, body) == "capacity"


@pytest.mark.parametrize("capacity", [1, 200])
def test_room_capacity_boundaries_are_accepted(capacity):
    body = ('{"id": "ab", "name": "N", "capacity": %d}' % capacity).encode()  # noqa: UP031
    assert parsing.parse_new_room(body).capacity == capacity


RESERVATION = (
    b'{"room_id": "andes", "date": "2027-04-01", "start": "09:00", "end": "10:00",'
    b' "title": " Sync ", "attendees": 3}'
)


def test_new_reservation_is_parsed_and_title_trimmed():
    new = parsing.parse_new_reservation(RESERVATION)
    assert (new.room_id, new.interval, new.title, new.attendees) == (
        "andes",
        Interval(540, 600),
        "Sync",
        3,
    )


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [
        ('"room_id": "andes"', '"room_id": 7', "room_id"),
        ('"room_id": "andes"', '"room_id": ""', "room_id"),
        ('"date": "2027-04-01"', '"date": "2027-4-1"', "date"),
        ('"date": "2027-04-01"', '"date": null', "date"),
        ('"start": "09:00"', '"start": "9:00"', "start"),
        ('"end": "10:00"', '"end": "10:05"', "end"),
        ('"end": "10:00"', '"end": "09:00"', "end"),
        ('"title": " Sync "', '"title": "   "', "title"),
        ('"title": " Sync "', '"title": "%s"' % ("t" * 121), "title"),  # noqa: UP031
        ('"attendees": 3', '"attendees": 0', "attendees"),
        ('"attendees": 3', '"attendees": "3"', "attendees"),
        ('"attendees": 3', '"attendees": 2.5', "attendees"),
        ('"attendees": 3', '"attendees": true', "attendees"),
        ('"attendees": 3', '"attendees": 3, "status": "cancelled"', "status"),
    ],
)
def test_invalid_reservation_field_is_named(old, new, field):
    body = RESERVATION.decode().replace(old, new).encode()
    assert invalid(parsing.parse_new_reservation, body) == field


def test_reservation_title_of_one_and_of_120_characters_is_accepted():
    short = RESERVATION.decode().replace(" Sync ", "x").encode()
    long = RESERVATION.decode().replace(" Sync ", "x" * 120).encode()
    assert parsing.parse_new_reservation(short).title == "x"
    assert len(parsing.parse_new_reservation(long).title) == 120


@pytest.mark.parametrize("body", [b"", b" \n", b"{}", b" {} \n"])
def test_cancel_accepts_empty_body_or_empty_object(body):
    parsing.check_cancel_body(body)


@pytest.mark.parametrize("body", [b"{", b"[]", b'{"reason": "x"}', b"null"])
def test_cancel_rejects_any_other_body(body):
    with pytest.raises(AppError) as error:
        parsing.check_cancel_body(body)
    assert error.value.code is ErrorCode.INVALID_REQUEST
