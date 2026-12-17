from datetime import date

import pytest

from meeting_rooms import domain
from meeting_rooms.domain import Interval, Room
from meeting_rooms.errors import AppError, ErrorCode


def test_touching_intervals_do_not_overlap():
    assert not Interval(540, 600).overlaps(Interval(600, 660))
    assert not Interval(600, 660).overlaps(Interval(540, 600))


def test_one_minute_of_shared_time_overlaps():
    assert Interval(540, 601).overlaps(Interval(600, 660))
    assert Interval(600, 660).overlaps(Interval(540, 601))


def test_contained_and_identical_intervals_overlap():
    assert Interval(540, 720).overlaps(Interval(600, 660))
    assert Interval(600, 660).overlaps(Interval(600, 660))


@pytest.mark.parametrize("text", ["2000-01-01", "2099-12-31", "2028-02-29"])
def test_parse_date_accepts_real_dates_in_range(text):
    assert domain.parse_date(text).isoformat() == text


@pytest.mark.parametrize(
    "text",
    ["1999-12-31", "2100-01-01", "2027-02-29", "2027-13-01", "2027-3-1", "20270301", "2027-03-01\n",
     "٢٠٢٧-٠٣-٠١", " 2027-03-01", ""],
)  # fmt: skip
def test_parse_date_rejects_other_text(text):
    with pytest.raises(ValueError, match=r".*"):
        domain.parse_date(text)


@pytest.mark.parametrize(
    ("text", "minutes"), [("00:00", 0), ("08:15", 495), ("19:45", 1185), ("23:45", 1425)]
)
def test_parse_clock_accepts_quarter_hours(text, minutes):
    assert domain.parse_clock(text) == minutes


@pytest.mark.parametrize(
    "text", ["8:00", "08:05", "24:00", "09:60", "09:00:00", "0900", "09:00\n", ""]
)
def test_parse_clock_rejects_other_text(text):
    with pytest.raises(ValueError, match=r".*"):
        domain.parse_clock(text)


def test_format_clock_pads_to_hh_mm():
    assert domain.format_clock(495) == "08:15"


def test_bookable_interval_may_span_the_whole_opening_window_limits():
    domain.check_bookable(Interval(8 * 60, 12 * 60), domain.DEFAULT_OPENING)
    domain.check_bookable(Interval(16 * 60, 20 * 60), domain.DEFAULT_OPENING)
    domain.check_bookable(Interval(9 * 60, 9 * 60 + 15), domain.DEFAULT_OPENING)


def test_start_before_opening_is_outside_opening_hours():
    with pytest.raises(AppError) as error:
        domain.check_bookable(Interval(7 * 60 + 45, 9 * 60), domain.DEFAULT_OPENING)
    assert error.value.code is ErrorCode.OUTSIDE_OPENING_HOURS
    assert error.value.field == "start"


def test_end_after_closing_is_outside_opening_hours():
    with pytest.raises(AppError) as error:
        domain.check_bookable(Interval(19 * 60, 20 * 60 + 15), domain.DEFAULT_OPENING)
    assert error.value.code is ErrorCode.OUTSIDE_OPENING_HOURS
    assert error.value.field == "end"


def test_duration_above_four_hours_is_rejected():
    with pytest.raises(AppError) as error:
        domain.check_bookable(Interval(8 * 60, 12 * 60 + 15), domain.DEFAULT_OPENING)
    assert error.value.code is ErrorCode.OUTSIDE_OPENING_HOURS


def test_duration_below_fifteen_minutes_is_rejected():
    with pytest.raises(AppError) as error:
        domain.check_bookable(Interval(9 * 60, 9 * 60 + 10), domain.DEFAULT_OPENING)
    assert error.value.code is ErrorCode.OUTSIDE_OPENING_HOURS


def test_attendees_equal_to_capacity_are_accepted():
    domain.check_capacity(Room("andes", "Andes", 8), 8)


def test_attendees_above_capacity_are_rejected():
    with pytest.raises(AppError) as error:
        domain.check_capacity(Room("andes", "Andes", 8), 9)
    assert error.value.code is ErrorCode.CAPACITY_EXCEEDED
    assert error.value.field == "attendees"


def test_empty_day_is_one_free_interval_of_the_opening_window():
    assert domain.free_intervals(domain.DEFAULT_OPENING, []) == [Interval(480, 1200)]


def test_free_intervals_are_the_gaps_between_bookings_in_chronological_order():
    booked = [Interval(630, 690), Interval(540, 600)]
    assert domain.free_intervals(domain.DEFAULT_OPENING, booked) == [
        Interval(480, 540),
        Interval(600, 630),
        Interval(690, 1200),
    ]


def test_back_to_back_bookings_leave_no_gap_between_them():
    booked = [Interval(480, 600), Interval(600, 720)]
    assert domain.free_intervals(domain.DEFAULT_OPENING, booked) == [Interval(720, 1200)]


def test_fully_booked_day_has_no_free_interval():
    booked = [Interval(480, 720), Interval(720, 960), Interval(960, 1200)]
    assert domain.free_intervals(domain.DEFAULT_OPENING, booked) == []


def test_free_interval_survives_bookings_that_touch_opening_and_closing():
    booked = [Interval(480, 540), Interval(1140, 1200)]
    assert domain.free_intervals(domain.DEFAULT_OPENING, booked) == [Interval(540, 1140)]


def test_is_free_ignores_touching_bookings_and_detects_overlap():
    booked = [Interval(540, 600)]
    assert domain.is_free(Interval(600, 660), booked)
    assert not domain.is_free(Interval(585, 660), booked)


MORNING_AND_AFTERNOON = (Interval(7 * 60, 12 * 60), Interval(13 * 60, 19 * 60))
TOUCHING = (Interval(8 * 60, 12 * 60), Interval(12 * 60, 14 * 60))


def test_weekday_of_a_date_is_computed_from_the_calendar_date():
    assert domain.Weekday.of(date(2027, 3, 15)) is domain.Weekday.MONDAY
    assert domain.Weekday.of(date(2027, 3, 21)) is domain.Weekday.SUNDAY


def test_default_calendar_is_open_08_to_20_every_day():
    calendar = domain.RoomCalendar.default()

    assert calendar.opening_on(date(2027, 3, 15)) == domain.DEFAULT_OPENING
    assert calendar.opening_on(date(2027, 3, 21)) == domain.DEFAULT_OPENING


def test_exception_replaces_the_weekly_opening_of_its_date_only():
    calendar = domain.RoomCalendar.default().with_exception(date(2027, 3, 15), ())

    assert calendar.opening_on(date(2027, 3, 15)) == ()
    assert calendar.opening_on(date(2027, 3, 22)) == domain.DEFAULT_OPENING


def test_removing_an_exception_restores_the_weekly_opening():
    calendar = domain.RoomCalendar.default().with_exception(date(2027, 3, 15), ())

    assert calendar.without_exception(date(2027, 3, 15)).opening_on(date(2027, 3, 15)) == (
        domain.DEFAULT_OPENING
    )


def test_weekly_schedule_of_the_weekday_applies():
    weekly = dict.fromkeys(domain.Weekday, domain.DEFAULT_OPENING)
    weekly[domain.Weekday.MONDAY] = MORNING_AND_AFTERNOON
    calendar = domain.RoomCalendar.default().with_weekly(weekly)

    assert calendar.opening_on(date(2027, 3, 15)) == MORNING_AND_AFTERNOON
    assert calendar.opening_on(date(2027, 3, 16)) == domain.DEFAULT_OPENING


def test_continuous_opening_joins_touching_intervals_only():
    assert domain.continuous_opening(TOUCHING) == [Interval(480, 840)]
    assert domain.continuous_opening(MORNING_AND_AFTERNOON) == [
        Interval(420, 720),
        Interval(780, 1140),
    ]


def test_interval_fits_when_it_spans_touching_intervals():
    assert domain.fits_opening(Interval(11 * 60, 13 * 60), TOUCHING)


def test_interval_does_not_fit_across_a_gap_or_beyond_the_ends():
    assert not domain.fits_opening(Interval(11 * 60, 14 * 60), MORNING_AND_AFTERNOON)
    assert not domain.fits_opening(Interval(7 * 60 + 45, 9 * 60), TOUCHING)
    assert not domain.fits_opening(Interval(13 * 60, 14 * 60 + 15), TOUCHING)


def test_interval_filling_exactly_one_opening_interval_fits():
    assert domain.fits_opening(Interval(13 * 60, 19 * 60), MORNING_AND_AFTERNOON)


def test_nothing_fits_a_closed_date():
    assert not domain.fits_opening(Interval(9 * 60, 10 * 60), ())


def test_start_in_a_gap_is_reported_on_start_and_end_beyond_closing_on_end():
    with pytest.raises(AppError) as in_gap:
        domain.check_bookable(Interval(12 * 60 + 15, 13 * 60 + 15), MORNING_AND_AFTERNOON)
    with pytest.raises(AppError) as beyond:
        domain.check_bookable(Interval(18 * 60, 19 * 60 + 15), MORNING_AND_AFTERNOON)

    assert in_gap.value.field == "start"
    assert beyond.value.field == "end"


def test_closed_date_message_says_the_room_is_closed():
    with pytest.raises(AppError, match="closed"):
        domain.check_bookable(Interval(9 * 60, 10 * 60), ())


def test_query_window_accepts_06_00_to_22_00_and_rejects_beyond():
    domain.check_query_window(Interval(6 * 60, 7 * 60))
    domain.check_query_window(Interval(21 * 60, 22 * 60))
    with pytest.raises(AppError) as before:
        domain.check_query_window(Interval(5 * 60 + 45, 7 * 60))
    with pytest.raises(AppError) as after:
        domain.check_query_window(Interval(21 * 60, 22 * 60 + 15))

    assert (before.value.code, before.value.field) == (ErrorCode.OUTSIDE_OPENING_HOURS, "start")
    assert (after.value.code, after.value.field) == (ErrorCode.OUTSIDE_OPENING_HOURS, "end")


def test_free_intervals_are_computed_per_opening_interval():
    booked = [Interval(14 * 60, 16 * 60)]

    assert domain.free_intervals(MORNING_AND_AFTERNOON, booked) == [
        Interval(420, 720),
        Interval(780, 840),
        Interval(960, 1140),
    ]


def test_free_intervals_across_touching_openings_are_merged():
    assert domain.free_intervals(TOUCHING, []) == [Interval(480, 840)]
    assert domain.free_intervals(TOUCHING, [Interval(600, 660)]) == [
        Interval(480, 600),
        Interval(660, 840),
    ]


def test_free_intervals_of_a_closed_date_are_empty():
    assert domain.free_intervals((), []) == []


def test_booking_straddling_two_openings_leaves_free_time_in_both():
    assert domain.free_intervals(MORNING_AND_AFTERNOON, [Interval(11 * 60, 14 * 60)]) == [
        Interval(420, 660),
        Interval(840, 1140),
    ]
