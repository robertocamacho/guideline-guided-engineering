from concurrent.futures import ThreadPoolExecutor

import pytest

from tests.support import assert_error


def test_rooms_are_listed_sorted_by_id_with_exact_fields(client):
    response = client.get("/api/rooms")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {
        "rooms": [
            {"id": "andes", "name": "Andes", "capacity": 8},
            {"id": "atacama", "name": "Atacama", "capacity": 4},
            {"id": "huascaran", "name": "Huascarán", "capacity": 20},
            {"id": "titicaca", "name": "Titicaca", "capacity": 12},
        ]
    }


def test_single_room_is_returned(client):
    response = client.get("/api/rooms/titicaca")

    assert response.status_code == 200
    assert response.json() == {"id": "titicaca", "name": "Titicaca", "capacity": 12}


@pytest.mark.parametrize("room_id", ["nowhere", "ANDES", "a%20b"])
def test_unknown_room_in_path_is_404_without_field(client, room_id):
    assert_error(client.get(f"/api/rooms/{room_id}"), 404, "room_not_found", None)


def test_registered_room_is_created_trimmed_and_listed(client):
    response = client.post(
        "/api/rooms", json={"id": "andes-2", "name": "  Andes 2 ", "capacity": 6}
    )

    assert response.status_code == 201
    assert response.json() == {"id": "andes-2", "name": "Andes 2", "capacity": 6}
    assert client.get("/api/rooms/andes-2").json() == response.json()
    listed = [room["id"] for room in client.get("/api/rooms").json()["rooms"]]
    assert listed == ["andes", "andes-2", "atacama", "huascaran", "titicaca"]


def test_duplicate_room_id_is_a_conflict_and_changes_nothing(client):
    response = client.post("/api/rooms", json={"id": "andes", "name": "Other", "capacity": 99})

    assert_error(response, 409, "room_exists", "id")
    assert client.get("/api/rooms/andes").json() == {"id": "andes", "name": "Andes", "capacity": 8}


def test_room_id_comparison_is_exact_not_trimmed_or_case_folded(client):
    response = client.post("/api/rooms", json={"id": "Andes", "name": "Other", "capacity": 3})

    assert_error(response, 422, "invalid_request", "id")


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ({"name": "N", "capacity": 1}, "id"),
        ({"id": "ab", "capacity": 1}, "name"),
        ({"id": "ab", "name": "N"}, "capacity"),
        ({"id": "ab", "name": "N", "capacity": 0}, "capacity"),
        ({"id": "ab", "name": "N", "capacity": 201}, "capacity"),
        ({"id": "ab", "name": "N", "capacity": "5"}, "capacity"),
        ({"id": "a", "name": "N", "capacity": 5}, "id"),
        ({"id": "ab", "name": " ", "capacity": 5}, "name"),
        ({"id": "ab", "name": "N", "capacity": 5, "extra": 1}, "extra"),
    ],
)
def test_invalid_room_body_is_rejected_and_nothing_is_registered(client, body, field):
    assert_error(client.post("/api/rooms", json=body), 422, "invalid_request", field)
    assert len(client.get("/api/rooms").json()["rooms"]) == 4


@pytest.mark.parametrize("raw", [b"", b"{oops", b"[1]", b"\xff"])
def test_malformed_room_body_is_invalid_request_with_null_field(client, raw):
    response = client.post("/api/rooms", content=raw, headers={"content-type": "application/json"})

    assert_error(response, 422, "invalid_request", None)


def test_room_with_quotes_and_markup_in_name_round_trips_as_text(client):
    name = "<b>O'Brien\"; DROP TABLE rooms;--</b>"
    client.post("/api/rooms", json={"id": "odd", "name": name, "capacity": 2})

    assert client.get("/api/rooms/odd").json()["name"] == name
    assert len(client.get("/api/rooms").json()["rooms"]) == 5


def test_concurrent_registration_of_the_same_room_creates_it_once(client):
    body = {"id": "race", "name": "Race", "capacity": 3}
    with ThreadPoolExecutor(max_workers=8) as pool:
        statuses = sorted(
            r.status_code
            for r in pool.map(lambda _: client.post("/api/rooms", json=body), range(8))
        )

    assert statuses == [201, 409, 409, 409, 409, 409, 409, 409]


def test_unknown_route_returns_json_not_found(client):
    assert_error(client.get("/api/nothing"), 404, "not_found", None)


def test_wrong_method_returns_json_method_not_allowed(client):
    assert_error(client.delete("/api/rooms"), 405, "method_not_allowed", None)
