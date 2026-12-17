from pathlib import Path

import pytest

from meeting_rooms.contracts import Availability, Reservation, free_intervals, validate_interval
from meeting_rooms.errors import AppError
from meeting_rooms.export_contracts import generate


def test_generated_browser_contract_matches_backend() -> None:
    assert Path("frontend/src/contracts.ts").read_text() == generate()


def test_free_intervals_merge_touching_occupancy() -> None:
    first = Reservation(
        id="one",
        room_id="andes",
        date="2027-03-15",
        start="08:00",
        end="09:00",
        title="First",
        attendees=1,
        status="active",
    )
    second = first.model_copy(update={"id": "two", "start": "09:00", "end": "10:00"})
    assert free_intervals([second, first])[0].start == "10:00"
    assert free_intervals([second, first])[0].end == "20:00"
    assert len(free_intervals([second, first])) == 1


def test_interval_validation_reports_order_before_other_domain_rules() -> None:
    with pytest.raises(AppError) as failure:
        validate_interval(Availability(date="2027-03-15", start="21:00", end="20:00", attendees=1))
    assert failure.value.code == "invalid_request"
    assert failure.value.field == "end"
