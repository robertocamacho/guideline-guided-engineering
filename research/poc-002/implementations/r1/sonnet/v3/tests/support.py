"""Helpers shared by the API tests."""

ERROR_KEYS = {"code", "message", "field"}


def assert_error(response, status, code, field):
    assert response.status_code == status
    assert response.headers["content-type"] == "application/json"
    body = response.json()
    assert set(body) == {"error"}
    assert set(body["error"]) == ERROR_KEYS
    assert body["error"]["code"] == code
    assert body["error"]["field"] == field
    assert body["error"]["message"].strip() != ""


def booking(**overrides: object) -> dict[str, object]:
    """A valid reservation body for room `andes` on a day without seed reservations."""
    body: dict[str, object] = {
        "room_id": "andes",
        "date": "2027-04-01",
        "start": "09:00",
        "end": "10:00",
        "title": "Planning",
        "attendees": 4,
    }
    return {**body, **overrides}


def interval(start: str, end: str) -> dict[str, str]:
    return {"start": start, "end": end}


def week(**days: object) -> dict[str, object]:
    """A weekly schedule body: 08:00-20:00 every day, except the given weekdays."""
    schedule: dict[str, object] = {
        name: [interval("08:00", "20:00")]
        for name in (
            "monday",
            "tuesday",
            "wednesday",
            "thursday",
            "friday",
            "saturday",
            "sunday",
        )
    }
    return {**schedule, **days}
