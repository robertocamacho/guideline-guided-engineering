"""First-start initialization of the database from the seed fixture."""

import json
import os
from datetime import date
from pathlib import Path
from typing import TypedDict

from meeting_rooms.domain import (
    Interval,
    Opening,
    Reservation,
    ReservationStatus,
    Room,
    Weekday,
    parse_clock,
    parse_date,
)
from meeting_rooms.repository import Database

DATABASE_FILE_NAME = "meeting-rooms.sqlite3"


class _SeedRoom(TypedDict):
    id: str
    name: str
    capacity: int


class _SeedReservation(TypedDict):
    id: str
    room_id: str
    date: str
    start: str
    end: str
    title: str
    attendees: int
    status: str


class _SeedInterval(TypedDict):
    start: str
    end: str


class _SeedException(TypedDict):
    date: str
    intervals: list[_SeedInterval]


class _Seed(TypedDict):
    rooms: list[_SeedRoom]
    reservations: list[_SeedReservation]
    schedules: dict[str, dict[str, list[_SeedInterval]]]
    exceptions: dict[str, list[_SeedException]]


def _opening(items: list[_SeedInterval]) -> Opening:
    return tuple(Interval(parse_clock(i["start"]), parse_clock(i["end"])) for i in items)


def _reservation(item: _SeedReservation) -> Reservation:
    day: date = parse_date(item["date"])
    return Reservation(
        id=item["id"],
        room_id=item["room_id"],
        day=day,
        interval=Interval(parse_clock(item["start"]), parse_clock(item["end"])),
        title=item["title"],
        attendees=item["attendees"],
        status=ReservationStatus(item["status"]),
    )


def open_database(data_dir: Path, seed_file: Path) -> Database:
    """Open `data_dir`'s database, first creating and seeding it when none exists.

    The seeded file is built under a temporary name and moved into place atomically, so an
    interrupted first start never leaves a half-initialized database behind.
    """
    data_dir.mkdir(parents=True, exist_ok=True)
    path = data_dir / DATABASE_FILE_NAME
    if path.exists():
        return Database(path)
    seed: _Seed = json.loads(seed_file.read_text(encoding="utf-8"))
    partial = data_dir / f"{DATABASE_FILE_NAME}.partial"
    partial.unlink(missing_ok=True)
    database = Database.create(partial)
    with database.write() as store:
        for room in seed["rooms"]:
            store.insert_room(Room(room["id"], room["name"], room["capacity"]))
        for item in seed["reservations"]:
            store.insert_seed_reservation(_reservation(item))
        for room_id, weekly in seed["schedules"].items():
            store.save_weekly(room_id, {Weekday(name): _opening(v) for name, v in weekly.items()})
        for room_id, exceptions in seed["exceptions"].items():
            for exception in exceptions:
                store.save_exception(
                    room_id, parse_date(exception["date"]), _opening(exception["intervals"])
                )
    os.replace(partial, path)
    return Database(path)
