"""Print a canonical JSON dump of the business state visible through the public API.

Used by runtime.sh for the read-only, persistence and reset checks.
Usage: python state.py URL STAGE            dump the running application
       python state.py --seed SEED STAGE    expected dump of a freshly initialized application
"""

import json
import sys

import httpx

DATES = ["2027-03-15", "2027-03-16", "2027-03-17", "2027-03-19", "2027-03-20"] + [
    f"2027-04-{day:02d}" for day in range(1, 31)
] + [f"2027-05-{day:02d}" for day in range(1, 8)]


DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def expected(seed_path, stage):
    seed = json.load(open(seed_path, encoding="utf-8"))
    rooms = sorted(seed["rooms"], key=lambda r: r["id"])
    state = {"rooms": rooms, "reservations": {}, "schedules": {}, "exceptions": {}}
    for date in DATES:
        rows = [r for r in seed["reservations"] if r["date"] == date]
        state["reservations"][date] = sorted(rows, key=lambda r: (r["room_id"], r["start"], r["id"]))
    if stage in {"s02", "s03"}:
        default = {d: [{"start": "08:00", "end": "20:00"}] for d in DAYS}
        for room in rooms:
            weekly = seed.get("schedules", {}).get(room["id"], default)
            state["schedules"][room["id"]] = {"room_id": room["id"], "weekly": weekly}
            items = sorted(seed.get("exceptions", {}).get(room["id"], []), key=lambda e: e["date"])
            state["exceptions"][room["id"]] = {"room_id": room["id"], "exceptions": items}
    return state


def main():
    if sys.argv[1] == "--seed":
        print(json.dumps(expected(sys.argv[2], sys.argv[3]), sort_keys=True, indent=1, ensure_ascii=False))
        return
    url, stage = sys.argv[1], sys.argv[2]
    with httpx.Client(base_url=url, timeout=15, trust_env=False) as client:
        rooms = client.get("/api/rooms").json()["rooms"]
        state = {"rooms": rooms, "reservations": {}, "schedules": {}, "exceptions": {}}
        for date in DATES:
            state["reservations"][date] = client.get("/api/reservations", params={"date": date}).json()["reservations"]
        if stage in {"s02", "s03"}:
            for room in rooms:
                state["schedules"][room["id"]] = client.get(f"/api/rooms/{room['id']}/schedule").json()
                state["exceptions"][room["id"]] = client.get(f"/api/rooms/{room['id']}/exceptions").json()
    print(json.dumps(state, sort_keys=True, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
