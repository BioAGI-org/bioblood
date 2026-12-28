"""Turn results/planted/mistakes.jsonl into tables, as PROTOCOL.md says. Prints Markdown."""

import collections
import json
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parent.parent
ROWS = [json.loads(line) for line in open(ROOT / "results/planted/mistakes.jsonl")]
ROWS = [row for row in ROWS if row["number"]]
COLUMNS = {"Python": ("python", {"compile"}), "Python + mypy": ("python", {"compile", "mypy"}), "Blood": ("blood", {"compile"})}
OUTCOMES = ["before running", "stops", "no effect", "silent"]
UNITS = sorted({row["unit"] for row in ROWS})
KINDS = list(dict.fromkeys(row["kind"] for row in ROWS))


def outcome(row, checkers):
    if checkers & set(row["caught_by"]):
        return "before running"
    wrong = {name for name, count in row["outcomes"].items() if count and not name.endswith(" pass")}
    if not wrong:
        return "no effect"
    return "silent" if any(name.endswith("silent") for name in wrong) else "stops"


def silent_on_valid(row, checkers):
    return outcome(row, checkers) == "silent" and "valid silent" in row["outcomes"]


def table_of(column, test, keep=lambda row, checkers: True):
    """{kind: {unit: share of mistakes for which `test` is true}}"""
    language, checkers = COLUMNS[column]
    cells = collections.defaultdict(lambda: collections.defaultdict(list))
    for row in ROWS:
        if row["language"] == language and keep(row, checkers):
            cells[row["kind"]][row["unit"]].append(test(row, checkers))
    return {kind: {unit: sum(v) / len(v) for unit, v in units.items()} for kind, units in cells.items()}


def share(cells, units=UNITS):
    """Each file counts equally within a kind, and each kind counts equally."""
    means = []
    for by_unit in cells.values():
        values = [by_unit[unit] for unit in units if unit in by_unit]
        if values:
            means.append(sum(values) / len(values))
    return sum(means) / len(means)


def interval(function, rounds=10_000):
    rng = random.Random(494)
    values = sorted(function(rng.choices(UNITS, k=len(UNITS))) for _ in range(rounds))
    return values[int(0.025 * rounds)], values[int(0.975 * rounds) - 1]


def percent(x):
    return f"{100 * x:.0f}%"


def line(*cells):
    print("| " + " | ".join(map(str, cells)) + " |")


def main():
    silent = {name: table_of(name, lambda row, c: outcome(row, c) == "silent") for name in COLUMNS}
    print("### All kinds together\n")
    line("What happened", *COLUMNS)
    line("---", *["---"] * 3)
    for wanted in OUTCOMES:
        shares = [share(table_of(name, lambda row, c, w=wanted: outcome(row, c) == w)) for name in COLUMNS]
        bold = "**" if wanted == "silent" else ""
        line(bold + wanted + bold, *[f"{bold}{percent(x)}{bold}" for x in shares])
    line("silent, 95% interval", *["{} to {}".format(*map(percent, interval(lambda u, t=t: share(t, u)))) for t in silent.values()])
    line("silent on valid input", *[percent(share(table_of(name, silent_on_valid))) for name in COLUMNS])
    visible = lambda row, c: outcome(row, c) != "no effect"
    line("silent, leaving out `no effect`", *[percent(share(table_of(n, lambda row, c: outcome(row, c) == "silent", visible))) for n in COLUMNS])
    line("mistakes planted", *[sum(row["language"] == language for row in ROWS) for language, _ in COLUMNS.values()])

    print("\n### Difference in `silent`, in percentage points\n")
    line("Comparison", "Difference", "95% interval")
    line("---", "---", "---")
    for name in ("Python", "Python + mypy"):
        a, b = silent[name], silent["Blood"]
        low, high = interval(lambda u: share(a, u) - share(b, u))
        line(f"{name} minus Blood", f"{100 * (share(a) - share(b)):.0f}", f"{100 * low:.0f} to {100 * high:.0f}")

    print("\n### `silent` by kind of mistake\n")
    line("Mistake", *COLUMNS, "planted, Python / Blood")
    line("---", *["---"] * 4)
    for kind in KINDS:
        counts = [sum(r["kind"] == kind and r["language"] == x for r in ROWS) for x in ("python", "blood")]
        line(kind, *[percent(share({kind: t[kind]})) for t in silent.values()], "{} / {}".format(*counts))

    print("\n### `before running` by kind of mistake\n")
    line("Mistake", *COLUMNS)
    line("---", *["---"] * 3)
    early = {name: table_of(name, lambda row, c: outcome(row, c) == "before running") for name in COLUMNS}
    for kind in KINDS:
        line(kind, *[percent(share({kind: t[kind]})) for t in early.values()])


if __name__ == "__main__":
    main()
