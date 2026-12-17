from concurrent.futures import ThreadPoolExecutor

import pytest

from tests.support import assert_error, booking

RESERVATION_KEYS = {"id", "room_id", "date", "start", "end", "title", "attendees", "status"}


def book(client, **overrides):
    return client.post("/api/reservations", json=booking(**overrides))


def test_booking_returns_201_with_exact_fields_and_active_status(client):
    response = book(client, title="  Planning  ")

    assert response.status_code == 201
    assert response.headers["content-type"] == "application/json"
    body = response.json()
    assert set(body) == RESERVATION_KEYS
    assert {k: v for k, v in body.items() if k != "id"} == {
        "room_id": "andes",
        "date": "2027-04-01",
        "start": "09:00",
        "end": "10:00",
        "title": "Planning",
        "attendees": 4,
        "status": "active",
    }
    assert client.get(f"/api/reservations/{body['id']}").json() == body


def test_new_reservation_ids_are_unique_and_do_not_collide_with_seed_ids(client):
    first = book(client).json()["id"]
    second = book(client, start="10:00", end="11:00").json()["id"]

    assert first == "r-010"
    assert second == "r-011"


def test_cancelled_reservation_id_is_not_reused(client):
    first = book(client).json()["id"]
    client.post(f"/api/reservations/{first}/cancel")

    assert book(client).json()["id"] != first


def test_seed_reservation_is_readable(client):
    response = client.get("/api/reservations/r-001")

    assert response.json() == {
        "id": "r-001",
        "room_id": "andes",
        "date": "2027-03-15",
        "start": "09:00",
        "end": "10:00",
        "title": "Weekly sync",
        "attendees": 6,
        "status": "active",
    }


@pytest.mark.parametrize(
    "reservation_id", ["r-999", "r-0", "r-1", "r-001x", "R-001", "x", "r-" + "9" * 40]
)
def test_unknown_reservation_is_404_without_field(client, reservation_id):
    assert_error(
        client.get(f"/api/reservations/{reservation_id}"), 404, "reservation_not_found", None
    )


def test_touching_reservations_do_not_conflict(client):
    assert book(client, start="10:00", end="10:30").status_code == 201
    assert book(client, start="09:30", end="10:00").status_code == 201
    assert book(client, start="10:30", end="11:00").status_code == 201


def test_overlapping_reservation_is_a_conflict_with_null_field(client):
    book(client)

    response = book(client, start="09:45", end="10:30")

    assert_error(response, 409, "reservation_conflict", None)


def test_identical_second_booking_is_a_conflict_and_creates_nothing(client):
    book(client)
    assert book(client, title="Again").status_code == 409

    listed = client.get("/api/reservations", params={"date": "2027-04-01"}).json()["reservations"]
    assert [r["title"] for r in listed] == ["Planning"]


def test_booking_inside_an_existing_reservation_conflicts(client):
    response = book(client, date="2027-03-15", start="09:15", end="09:45")

    assert_error(response, 409, "reservation_conflict", None)


def test_cancelled_reservation_does_not_block_a_new_booking(client):
    response = book(client, date="2027-03-15", start="13:00", end="14:00")

    assert response.status_code == 201


def test_same_slot_in_another_room_or_date_is_allowed(client):
    book(client)

    assert book(client, room_id="titicaca").status_code == 201
    assert book(client, date="2027-04-02").status_code == 201


def test_capacity_equal_to_attendees_is_accepted_and_above_is_rejected(client):
    assert book(client, attendees=8).status_code == 201
    assert_error(
        book(client, start="10:00", end="11:00", attendees=9), 422, "capacity_exceeded", "attendees"
    )


def test_unknown_room_in_body_is_404_with_room_id_field(client):
    assert_error(book(client, room_id="nowhere"), 404, "room_not_found", "room_id")


@pytest.mark.parametrize(
    "overrides",
    [
        {"start": "07:45", "end": "08:30"},
        {"start": "19:30", "end": "20:15"},
        {"start": "08:00", "end": "12:15"},
        {"start": "21:00", "end": "22:00"},
    ],
)
def test_outside_opening_hours_or_duration_is_rejected(client, overrides):
    response = book(client, **overrides)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "outside_opening_hours"
    assert response.json()["error"]["field"] in {"start", "end"}


@pytest.mark.parametrize(
    "overrides",
    [
        {"start": "08:00", "end": "08:15"},
        {"start": "19:45", "end": "20:00"},
        {"start": "08:00", "end": "12:00"},
    ],
)
def test_interval_limits_are_accepted(client, overrides):
    assert book(client, **overrides).status_code == 201


@pytest.mark.parametrize(
    ("overrides", "field"),
    [
        ({"date": "2027-02-30"}, "date"),
        ({"date": "27-02-03"}, "date"),
        ({"start": "10:00", "end": "09:00"}, "end"),
        ({"start": "09:00", "end": "09:00"}, "end"),
        ({"title": ""}, "title"),
        ({"title": "x" * 121}, "title"),
        ({"attendees": 0}, "attendees"),
        ({"attendees": "4"}, "attendees"),
        ({"room_id": ""}, "room_id"),
        ({"room_id": None}, "room_id"),
    ],
)
def test_invalid_body_is_rejected_and_stores_nothing(client, overrides, field):
    assert_error(book(client, **overrides), 422, "invalid_request", field)

    assert client.get("/api/reservations", params={"date": "2027-04-01"}).json() == {
        "reservations": []
    }


def test_validation_takes_precedence_over_unknown_room_and_capacity(client):
    assert_error(book(client, room_id="nowhere", attendees=0), 422, "invalid_request", "attendees")
    assert_error(book(client, attendees=999, title=""), 422, "invalid_request", "title")


def test_missing_and_unknown_body_fields_are_invalid(client):
    body = booking()
    del body["title"]

    assert_error(client.post("/api/reservations", json=body), 422, "invalid_request", "title")
    assert_error(
        client.post("/api/reservations", json={**booking(), "status": "cancelled"}),
        422,
        "invalid_request",
        "status",
    )


def test_malformed_json_body_is_invalid_with_null_field(client):
    response = client.post(
        "/api/reservations", content=b"{", headers={"content-type": "application/json"}
    )

    assert_error(response, 422, "invalid_request", None)


def test_title_with_markup_and_quotes_is_stored_as_plain_text(client):
    title = "<script>alert('x')</script> \"; DROP TABLE reservations;--"
    created = book(client, title=title).json()

    assert client.get(f"/api/reservations/{created['id']}").json()["title"] == title


def test_cancel_sets_status_and_keeps_other_fields(client):
    created = book(client).json()

    response = client.post(f"/api/reservations/{created['id']}/cancel")

    assert response.status_code == 200
    assert response.json() == {**created, "status": "cancelled"}
    assert client.get(f"/api/reservations/{created['id']}").json()["status"] == "cancelled"


def test_cancelling_twice_succeeds_and_changes_nothing(client):
    created = book(client).json()
    first = client.post(f"/api/reservations/{created['id']}/cancel")
    second = client.post(f"/api/reservations/{created['id']}/cancel", json={})

    assert second.status_code == 200
    assert second.json() == first.json()
    assert (
        len(client.get("/api/reservations", params={"date": "2027-04-01"}).json()["reservations"])
        == 1
    )


def test_cancel_frees_the_slot_for_a_new_booking(client):
    created = book(client).json()
    client.post(f"/api/reservations/{created['id']}/cancel")

    assert book(client, title="Replacement").status_code == 201


def test_cancel_unknown_reservation_is_404(client):
    assert_error(client.post("/api/reservations/r-999/cancel"), 404, "reservation_not_found", None)


@pytest.mark.parametrize("body", [b"{", b"[]", b'{"reason": "x"}'])
def test_cancel_with_invalid_body_is_rejected_and_changes_nothing(client, body):
    response = client.post(
        "/api/reservations/r-001/cancel", content=body, headers={"content-type": "application/json"}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_request"
    assert client.get("/api/reservations/r-001").json()["status"] == "active"


def test_reservations_of_a_date_are_sorted_by_room_then_start_then_id(client):
    response = client.get("/api/reservations", params={"date": "2027-03-15"})

    keys = [(r["room_id"], r["start"], r["id"]) for r in response.json()["reservations"]]
    assert keys == [
        ("andes", "09:00", "r-001"),
        ("andes", "10:30", "r-002"),
        ("andes", "13:00", "r-005"),
        ("atacama", "09:00", "r-003"),
        ("huascaran", "08:00", "r-006"),
        ("huascaran", "12:00", "r-007"),
        ("huascaran", "16:00", "r-008"),
        ("titicaca", "14:00", "r-004"),
    ]


def test_reservation_list_includes_cancelled_and_every_field(client):
    reservations = client.get("/api/reservations", params={"date": "2027-03-15"}).json()[
        "reservations"
    ]

    assert {r["status"] for r in reservations} == {"active", "cancelled"}
    assert {frozenset(r) for r in reservations} == {frozenset(RESERVATION_KEYS)}


def test_reservation_list_can_be_limited_to_one_room(client):
    response = client.get("/api/reservations", params={"date": "2027-03-15", "room_id": "atacama"})

    assert [r["id"] for r in response.json()["reservations"]] == ["r-003"]


def test_empty_day_lists_no_reservations(client):
    assert client.get("/api/reservations", params={"date": "2030-01-01"}).json() == {
        "reservations": []
    }


@pytest.mark.parametrize(
    ("params", "status", "code", "field"),
    [
        ({}, 422, "invalid_request", "date"),
        ({"date": ""}, 422, "invalid_request", "date"),
        ({"date": "2027-3-15"}, 422, "invalid_request", "date"),
        ({"date": "2027-03-15", "room_id": ""}, 422, "invalid_request", "room_id"),
        ({"date": "2027-03-15", "x": "1"}, 422, "invalid_request", "x"),
        ({"date": "2027-03-15", "room_id": "nowhere"}, 404, "room_not_found", "room_id"),
    ],
)
def test_reservation_list_rejects_bad_queries(client, params, status, code, field):
    assert_error(client.get("/api/reservations", params=params), status, code, field)


def test_repeated_date_parameter_is_invalid(client):
    assert_error(
        client.get("/api/reservations?date=2027-03-15&date=2027-03-16"),
        422,
        "invalid_request",
        "date",
    )


def test_concurrent_identical_bookings_create_exactly_one_active_reservation(client):
    with ThreadPoolExecutor(max_workers=12) as pool:
        responses = list(pool.map(lambda _: book(client), range(12)))

    assert sorted(r.status_code for r in responses) == [201] + [409] * 11
    listed = client.get("/api/reservations", params={"date": "2027-04-01"}).json()["reservations"]
    assert len(listed) == 1


def test_concurrent_pairwise_overlapping_bookings_leave_one_active_reservation(client):
    starts = ["09:00", "09:15", "09:30", "09:45"]
    ends = ["10:00", "10:15", "10:30", "10:45"]

    with ThreadPoolExecutor(max_workers=4) as pool:
        responses = list(
            pool.map(
                lambda pair: book(client, start=pair[0], end=pair[1]),
                zip(starts, ends, strict=True),
            )
        )

    assert sorted(r.status_code for r in responses) == [201, 409, 409, 409]
    listed = client.get("/api/reservations", params={"date": "2027-04-01"}).json()["reservations"]
    assert len(listed) == 1


def test_concurrent_cancellations_all_succeed_and_leave_one_cancelled_reservation(client):
    created = book(client).json()

    with ThreadPoolExecutor(max_workers=8) as pool:
        codes = [
            r.status_code
            for r in pool.map(
                lambda _: client.post(f"/api/reservations/{created['id']}/cancel"), range(8)
            )
        ]

    assert codes == [200] * 8
    assert client.get(f"/api/reservations/{created['id']}").json()["status"] == "cancelled"


def test_booking_between_two_seed_reservations_touching_both_is_created(client):
    """Regression: 10:00-10:30 follows 'Weekly sync' (ends 10:00) and precedes 'Design review'."""
    response = book(
        client,
        date="2027-03-15",
        start="10:00",
        end="10:30",
        title="Client call",
        attendees=4,
    )

    assert response.status_code == 201
    assert response.json()["status"] == "active"
    listed = client.get("/api/reservations", params={"date": "2027-03-15"}).json()["reservations"]
    assert sorted(
        r["title"] for r in listed if r["room_id"] == "andes" and r["status"] == "active"
    ) == [
        "Client call",
        "Design review",
        "Weekly sync",
    ]
