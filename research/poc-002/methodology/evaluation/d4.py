"""D4 aggregation (03-evaluation-rubrics.md): five 0-4 sub-ratings or "NE" -> D4 rating and points /25.

  d4.py RATING_A RATING_B RATING_C RATING_D RATING_E   aggregate one evaluation
  d4.py --check                                        validate the representative combinations

Sub-criteria: a diagnosis, b navigation, c change impact, d developer autonomy, e verification effort.
Gates (a, d, e) cannot be compensated when materially deficient (rating <= 1).
"""

import statistics
import sys

GATES = ("a", "d", "e")
NAMES = ("a", "b", "c", "d", "e")


def aggregate(ratings):
    """Return (D4 rating, rule trace) for a mapping of sub-criterion -> 0-4 or "NE"."""
    if any(ratings[name] == "NE" for name in NAMES):
        return "NE", ["a sub-criterion is NE"]
    values = [ratings[name] for name in NAMES]
    rating = int(statistics.median(values))
    trace = [f"median {rating}"]
    if min(values) < 3 and rating > 3:
        rating, trace = 3, [*trace, "4 needs every sub-rating >= 3"]
    for name in NAMES:
        limit = ratings[name] if name in GATES else ratings[name] + 1
        if ratings[name] <= 1 and rating > limit:
            rating, trace = limit, [*trace, f"{name}={ratings[name]} caps at {limit}"]
    return rating, trace


CASES = [  # (a, b, c, d, e) -> expected D4, rationale
    ((3, 3, 4, 3, 3), 3, "PoC-001 ceiling: a localized diff alone does not give 4"),
    ((4, 4, 4, 4, 4), 4, "excellent on every sub-criterion"),
    ((4, 4, 4, 3, 3), 4, "excellent overall, two good sub-criteria"),
    ((4, 4, 3, 3, 3), 3, "mostly good"),
    ((4, 4, 4, 4, 2), 3, "a limitation prevents 4"),
    ((4, 4, 4, 4, 1), 1, "verification materially deficient: not compensated"),
    ((1, 4, 4, 4, 4), 1, "diagnosis materially deficient: not compensated"),
    ((4, 4, 4, 0, 4), 0, "needs a specialist or rewrite: not compensated"),
    ((4, 1, 4, 4, 4), 2, "navigation deficient: compensated by at most one level"),
    ((4, 4, 0, 4, 4), 1, "shotgun changes or regressions: compensated by at most one level"),
    ((2, 2, 2, 2, 2), 2, "acceptable with limitations"),
    ((2, 3, 3, 2, 3), 3, "median of good and acceptable"),
    ((3, 2, 2, 3, 2), 2, "median of acceptable and good"),
    ((2, 4, 4, 2, 4), 3, "two acceptable gates prevent 4"),
    ((0, 0, 0, 0, 0), 0, "deficient"),
    ((4, "NE", 4, 4, 4), "NE", "missing evidence"),
]


def check():
    failures = 0
    for values, expected, why in CASES:
        rating, trace = aggregate(dict(zip(NAMES, values)))
        ok = rating == expected
        failures += not ok
        points = "NE" if rating == "NE" else f"{25 * rating / 4:.2f}"
        print(f"{'PASS' if ok else 'FAIL'} {values} -> D4 {rating} ({points}/25); expected {expected}: {why}; {'; '.join(trace)}")
    return 1 if failures else 0


def main(argv):
    if argv == ["--check"]:
        return check()
    if len(argv) != 5:
        print(__doc__)
        return 2
    values = {name: value if value == "NE" else int(value) for name, value in zip(NAMES, argv)}
    if any(value != "NE" and not 0 <= value <= 4 for value in values.values()):
        print("Ratings must be 0-4 or NE")
        return 2
    rating, trace = aggregate(values)
    print(f"D4 {rating} ({'NE' if rating == 'NE' else f'{25 * rating / 4:.2f}'}/25): {'; '.join(trace)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
