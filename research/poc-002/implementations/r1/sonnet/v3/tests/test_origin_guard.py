import pytest

from tests.support import assert_error, booking

FOREIGN = {"origin": "http://evil.example"}


def test_post_with_foreign_origin_is_rejected_and_changes_nothing(client):
    response = client.post("/api/reservations", json=booking(), headers=FOREIGN)

    assert_error(response, 403, "foreign_origin", None)
    assert client.get("/api/reservations", params={"date": "2027-04-01"}).json() == {
        "reservations": []
    }


def test_cancel_with_foreign_origin_is_rejected_and_changes_nothing(client):
    response = client.post("/api/reservations/r-001/cancel", headers=FOREIGN)

    assert_error(response, 403, "foreign_origin", None)
    assert client.get("/api/reservations/r-001").json()["status"] == "active"


def test_room_registration_with_foreign_origin_is_rejected(client):
    response = client.post(
        "/api/rooms", json={"id": "ab", "name": "N", "capacity": 2}, headers=FOREIGN
    )

    assert_error(response, 403, "foreign_origin", None)


def test_origin_with_another_port_is_foreign(client):
    headers = {"origin": "http://testserver:9999"}

    assert client.post("/api/reservations/r-001/cancel", headers=headers).status_code == 403


def test_opaque_null_origin_is_foreign(client):
    assert (
        client.post("/api/reservations/r-001/cancel", headers={"origin": "null"}).status_code == 403
    )


def test_sec_fetch_site_cross_site_is_rejected(client):
    headers = {"sec-fetch-site": "cross-site"}

    assert client.post("/api/reservations/r-001/cancel", headers=headers).status_code == 403


def test_same_origin_browser_request_is_accepted(client):
    headers = {"origin": "http://testserver", "sec-fetch-site": "same-origin"}

    assert client.post("/api/reservations/r-001/cancel", headers=headers).status_code == 200


def test_request_without_origin_headers_is_accepted(client):
    assert client.post("/api/reservations", json=booking()).status_code == 201


@pytest.mark.parametrize("path", ["/api/rooms", "/api/availability?x=1", "/api/reservations/r-001"])
def test_reads_with_foreign_origin_are_not_blocked_and_no_cors_headers_are_sent(client, path):
    response = client.get(path, headers=FOREIGN)

    assert response.status_code in {200, 422}
    assert "access-control-allow-origin" not in response.headers


def test_preflight_gets_no_cors_permission(client):
    headers = {"origin": "http://evil.example", "access-control-request-method": "POST"}

    response = client.options("/api/reservations", headers=headers)

    assert "access-control-allow-origin" not in response.headers
