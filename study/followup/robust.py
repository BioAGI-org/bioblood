"""Added after review. The main comparisons again, with tests that suit ten programs, leaving out one program at a time."""

import itertools
import math
import pathlib
import random
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "planted"), str(ROOT / "verification")]
from compare import PROGRAMS, ROWS, mean, tally
import importlib.util

found = importlib.util.spec_from_file_location("planted_analyse", ROOT / "planted/analyse.py")
planted = importlib.util.module_from_spec(found)
found.loader.exec_module(planted)
T95 = {8: 2.306, 9: 2.262, 10: 2.228}  # Student's t, two-sided 95%, by degrees of freedom.


def summary(name, gaps):
    n, middle = len(gaps), statistics.mean(gaps)
    half = T95[n - 1] * statistics.stdev(gaps) / math.sqrt(n)
    # If the labels meant nothing, each difference could as well have had the other sign.
    flips = [abs(sum(s * g for s, g in zip(signs, gaps))) for signs in itertools.product((1, -1), repeat=n)]
    p = sum(f >= abs(sum(gaps)) - 1e-9 for f in flips) / len(flips)
    print(f"| {name} | {middle:.1f} | {middle - half:.1f} to {middle + half:.1f} | {p:.2f} | {statistics.median(gaps):.1f} |")


def by_unit(column):
    silent = planted.table_of(column, lambda row, c: planted.outcome(row, c) == "silent")
    return {u: 100 * statistics.mean(v[u] for v in silent.values() if u in v) for u in planted.UNITS}


print("| Comparison | Mean | 95% t interval | Sign-flip p | Median |\n| --- | --- | --- | --- | --- |")
a, m, b = (by_unit(c) for c in ("Python", "Python + mypy", "Blood"))
summary("A: silent, plain Python minus Blood", [a[u] - b[u] for u in planted.UNITS])
summary("A: silent, Python with mypy minus Blood", [m[u] - b[u] for u in planted.UNITS])
w, o = tally(ROWS["with"]), tally(ROWS["without"])
summary("B: caught, Blood minus Python, with list", [mean(w, [p], ["blood"]) - mean(w, [p], ["python"]) for p in PROGRAMS])
summary("B2: caught, Blood minus Python, no list", [mean(o, [p], ["blood"]) - mean(o, [p], ["python"]) for p in PROGRAMS])
gaps = {p: mean(w, [p]) - mean(o, [p]) for p in PROGRAMS}
summary("B2: caught, with list minus without", list(gaps.values()))
for p in PROGRAMS:
    summary(f"... leaving out {p}", [g for q, g in gaps.items() if q != p])


def resampled(programs, rounds=10_000):
    rng = random.Random(494)
    means = sorted(statistics.mean(gaps[p] for p in rng.choices(programs, k=len(programs))) for _ in range(rounds))
    return f"{means[int(0.025 * rounds)]:.1f} to {means[int(0.975 * rounds) - 1]:.1f}"


print("\nThe same difference by resampling, the planned method:\n\n| Programs | 95% interval |\n| --- | --- |")
print(f"| all ten | {resampled(PROGRAMS)} |")
for p in PROGRAMS:
    print(f"| without {p} | {resampled([q for q in PROGRAMS if q != p])} |")
