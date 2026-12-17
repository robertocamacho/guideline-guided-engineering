"""Unit evidence for precedence, merging and free-time subtraction."""

from meeting_rooms.contracts import CalendarException, Interval, Reservation, free_intervals
from meeting_rooms.openings import default_schedule, effective_opening, is_open


def test_default_schedule_is_independent_of_the_system_date() -> None:
    assert effective_opening(default_schedule(), "2000-01-01", None) == [
        Interval(start="08:00", end="20:00")
    ]
    assert effective_opening(default_schedule(), "2099-12-31", None) == [
        Interval(start="08:00", end="20:00")
    ]


def test_exception_closure_and_touching_intervals_override_weekly() -> None:
    assert (
        effective_opening(
            default_schedule(), "2027-03-17", CalendarException(date="2027-03-17", intervals=[])
        )
        == []
    )
    intervals = effective_opening(
        default_schedule(),
        "2027-03-17",
        CalendarException(
            date="2027-03-17",
            intervals=[Interval(start="06:00", end="12:00"), Interval(start="12:00", end="22:00")],
        ),
    )
    assert intervals == [Interval(start="06:00", end="22:00")]
    assert is_open(intervals, "11:00", "13:00")
    assert is_open(intervals, "06:00", "22:00")
    assert not is_open(intervals, "05:45", "06:00")
    assert not is_open(intervals, "22:00", "22:15")
    assert not is_open([], "08:00", "08:15")


def test_gaps_cannot_be_spanned_and_free_intervals_stay_inside_opening() -> None:
    openings = [
        Interval(start="06:00", end="08:00"),
        Interval(start="09:00", end="10:00"),
        Interval(start="10:00", end="12:00"),
    ]
    reservation = Reservation(
        id="one",
        room_id="andes",
        date="2027-03-18",
        start="09:30",
        end="10:30",
        title="Touching",
        attendees=1,
        status="active",
    )
    cancelled = reservation.model_copy(
        update={"id": "two", "start": "06:00", "end": "08:00", "status": "cancelled"}
    )
    assert not is_open(openings, "07:45", "09:15")
    assert free_intervals([reservation, cancelled], openings) == [
        Interval(start="06:00", end="08:00"),
        Interval(start="09:00", end="09:30"),
        Interval(start="10:30", end="12:00"),
    ]
    assert free_intervals([reservation], []) == []
