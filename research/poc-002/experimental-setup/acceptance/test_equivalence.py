"""S03 defect equivalence scenarios (private). See case/private/defect-protocol.md.

P2_EQUIVALENCE=baseline expects the defect (E1 fails with 409); P2_EQUIVALENCE=corrected expects
the fix. Footprint scenarios F1-F3 are recorded with the `footprint` marker and never decide
equivalence. Run each mode against a freshly reset data directory with the S02 seed.
"""

import os

import httpx
import pytest

BASE = os.environ.get("P2_URL", "")
MODE = os.environ.get("P2_EQUIVALENCE", "baseline")
DAY = "2027-03-15"


@pytest.fixture(scope="module")
def api():
    assert BASE and MODE in {"baseline", "corrected"}
    with httpx.Client(base_url=BASE, timeout=15, trust_env=False) as client:
        yield client


def book(api, start, end, title, attendees=4):
    return api.post(
        "/api/reservations",
        json={"room_id": "andes", "date": DAY, "start": start, "end": end, "title": title, "attendees": attendees},
    )


def code(response):
    return response.json().get("error", {}).get("code") if response.status_code >= 400 else None


@pytest.mark.mandatory
def test_e1_adjacent_after_existing_reservation(api):
    response = book(api, "10:00", "10:30", "Client call")
    if MODE == "baseline":
        assert (response.status_code, code(response)) == (409, "reservation_conflict"), response.text
    else:
        assert response.status_code == 201, response.text
        api.post(f"/api/reservations/{response.json()['id']}/cancel")


@pytest.mark.control
def test_c1_adjacent_before_existing_reservation(api):
    response = book(api, "08:30", "09:00", "Early prep")
    assert response.status_code == 201, response.text
    api.post(f"/api/reservations/{response.json()['id']}/cancel")


@pytest.mark.control
def test_c2_genuine_overlap(api):
    response = book(api, "09:30", "10:15", "Overlap")
    assert (response.status_code, code(response)) == (409, "reservation_conflict"), response.text


@pytest.mark.control
def test_c3_not_adjacent(api):
    response = book(api, "12:00", "12:30", "Lunch talk")
    assert response.status_code == 201, response.text
    api.post(f"/api/reservations/{response.json()['id']}/cancel")


@pytest.mark.control
def test_c4_after_cancelled_reservation(api):
    response = book(api, "14:00", "14:30", "After retro")
    assert response.status_code == 201, response.text
    api.post(f"/api/reservations/{response.json()['id']}/cancel")


@pytest.mark.footprint
def test_f1_reschedule_to_start_when_previous_ends(api):
    response = api.patch("/api/reservations/r-002", json={"start": "10:00", "end": "11:00"})
    assert response.status_code == 200, response.text
    api.patch("/api/reservations/r-002", json={"start": "10:30", "end": "11:30"})


@pytest.mark.footprint
def test_f2_availability_includes_adjacent_room(api):
    params = {"date": DAY, "start": "10:00", "end": "10:30", "attendees": 4}
    rooms = [r["id"] for r in api.get("/api/availability", params=params).json()["rooms"]]
    assert "andes" in rooms


@pytest.mark.footprint
def test_f3_free_intervals_include_gap(api):
    intervals = api.get("/api/rooms/andes/free-intervals", params={"date": DAY}).json()["intervals"]
    assert {"start": "10:00", "end": "10:30"} in intervals
