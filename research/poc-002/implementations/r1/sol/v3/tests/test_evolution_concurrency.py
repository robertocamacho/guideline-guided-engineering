"""Real writer races preserve active occupancy and effective opening invariants."""

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

from meeting_rooms.api import ROOT
from meeting_rooms.contracts import CalendarException, Interval, NewReservation, Reschedule
from meeting_rooms.errors import AppError
from meeting_rooms.openings import default_schedule
from meeting_rooms.persistence import Store
from meeting_rooms.service import ReservationsService


def outcome(action: Callable[[], object], barrier: Barrier) -> str:
    """Synchronize writer attempts and expose controlled rejection codes."""
    barrier.wait()
    try:
        action()
        return "accepted"
    except AppError as error:
        return error.code


def test_two_reschedules_to_same_interval_have_one_winner(tmp_path: Path) -> None:
    service = ReservationsService(Store(tmp_path, ROOT / "fixtures/seed.json"))
    changes = Reschedule(date="2027-03-18", start="10:00", end="11:00")
    barrier = Barrier(2)
    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(outcome, lambda: service.reschedule("r-001", changes), barrier)
        second = executor.submit(outcome, lambda: service.reschedule("r-002", changes), barrier)
        results = sorted([first.result(), second.result()])
    assert results == ["accepted", "reservation_conflict"]
    with service.store.transaction() as session:
        assert len(session.reservations("2027-03-18", "andes")) == 1
        assert len(session.reservations("2027-03-15", "andes")) == 2


def test_weekly_closure_and_booking_cannot_both_succeed(tmp_path: Path) -> None:
    service = ReservationsService(Store(tmp_path, ROOT / "fixtures/seed.json"))
    weekly = default_schedule()
    weekly.thursday = []
    request = NewReservation(
        room_id="andes", date="2027-03-18", start="10:00", end="11:00", title="Race", attendees=1
    )
    barrier = Barrier(2)
    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(outcome, lambda: service.save_schedule("andes", weekly), barrier)
        second = executor.submit(outcome, lambda: service.book(request), barrier)
        results = sorted([first.result(), second.result()])
    assert results in (["accepted", "opening_conflict"], ["accepted", "outside_opening_hours"])
    with service.store.transaction() as session:
        assert (
            len(session.reservations("2027-03-18", "andes")),
            bool(session.schedule("andes").thursday),
        ) in ((1, True), (0, False))


def test_exception_deletion_and_late_booking_cannot_both_succeed(tmp_path: Path) -> None:
    service = ReservationsService(Store(tmp_path, ROOT / "fixtures/seed.json"))
    service.save_exception(
        "andes",
        CalendarException(date="2027-03-18", intervals=[Interval(start="20:00", end="22:00")]),
    )
    request = NewReservation(
        room_id="andes",
        date="2027-03-18",
        start="21:00",
        end="22:00",
        title="Late race",
        attendees=1,
    )
    barrier = Barrier(2)
    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(
            outcome, lambda: service.delete_exception("andes", "2027-03-18"), barrier
        )
        second = executor.submit(outcome, lambda: service.book(request), barrier)
        results = sorted([first.result(), second.result()])
    assert results in (["accepted", "opening_conflict"], ["accepted", "outside_opening_hours"])
    with service.store.transaction() as session:
        assert (
            len(session.reservations("2027-03-18", "andes")),
            session.exception("andes", "2027-03-18") is not None,
        ) in ((1, True), (0, False))


def test_repeated_identical_reschedule_is_safe(tmp_path: Path) -> None:
    service = ReservationsService(Store(tmp_path, ROOT / "fixtures/seed.json"))
    changes = Reschedule(start="09:15", end="10:15")
    first = service.reschedule("r-001", changes)
    second = service.reschedule("r-001", changes)
    assert second == first
    with service.store.transaction() as session:
        assert len(session.reservations("2027-03-15", "andes")) == 3
