"""Tables for experiment B, as PROTOCOL.md says. Prints Markdown."""

import collections
import json
import os
import pathlib
import random
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "planted")]
import analyse as planted

# RESULTS picks another folder under results/, such as `verification-no-list`.
FOLDER = ROOT / "results" / os.environ.get("RESULTS", "verification")
ROWS = [json.loads(line) for line in open(FOLDER / "checks.jsonl")]
PROGRAMS = sorted({row["program"] for row in ROWS})
LANGUAGES = ["python", "blood"]
NAMES = {"python": "Python", "blood": "Blood"}
LEVELS = ["all", "bounded", "samples", "running", "none"]


def cell(program, language):
    """(caught, planted, left out, false alarm) for one agent."""
    mine = [r for r in ROWS if r["program"] == program and r["language"] == language]
    alarm = any(r["outcome"] != "quiet" for r in mine if r["number"] < 0)
    mistakes = [r for r in mine if r["number"] > 0]
    used = [r for r in mistakes if r["outcome"] != "line gone"]
    caught = 0 if alarm else sum(r["outcome"] in ("caught", "timeout") for r in used)
    return caught, len(used), len(mistakes) - len(used), alarm


CELLS = {(p, l): cell(p, l) for p in PROGRAMS for l in LANGUAGES}
SHARE = {key: caught / used for key, (caught, used, _, _) in CELLS.items()}


def mean(language, programs=PROGRAMS):
    return sum(SHARE[p, language] for p in programs) / len(programs)


def interval(function, rounds=10_000):
    rng = random.Random(494)
    values = sorted(function(rng.choices(PROGRAMS, k=len(PROGRAMS))) for _ in range(rounds))
    return values[int(0.025 * rounds)], values[int(0.975 * rounds) - 1]


def line(*cells):
    print("| " + " | ".join(map(str, cells)) + " |")


def main():
    print("### Silent mistakes caught\n")
    line("Program", *[NAMES[l] for l in LANGUAGES])
    line("---", "---", "---")
    for p in PROGRAMS:
        line(p, *["{} of {}{}{}".format(*CELLS[p, l][:2], f", {CELLS[p, l][2]} left out" * bool(CELLS[p, l][2]), " (false alarm)" * CELLS[p, l][3]) for l in LANGUAGES])
    line("**Mean of the ten**", *[f"**{100 * mean(l):.0f}%**" for l in LANGUAGES])
    line("95% interval", *["{:.0f}% to {:.0f}%".format(*[100 * x for x in interval(lambda u, l=l: mean(l, u))]) for l in LANGUAGES])
    low, high = interval(lambda u: mean("blood", u) - mean("python", u))
    print(f"\nBlood minus Python: {100 * (mean('blood') - mean('python')):.1f} points, 95% interval {100 * low:.1f} to {100 * high:.1f}.")

    print("\n### Of every mistake planted in these ten programs, how many are still silent\n")
    line("", *[NAMES[l] for l in LANGUAGES])
    line("---", "---", "---")
    before, after = [], []
    for l, column in zip(LANGUAGES, ("Python + mypy", "Blood")):
        _, checkers = planted.COLUMNS[column]
        total = silent = left = 0
        for p in PROGRAMS:
            mine = [r for r in planted.ROWS if r["language"] == l and r["unit"] == p]
            quiet = sum(planted.outcome(r, checkers) == "silent" for r in mine)
            total, silent = total + len(mine), silent + quiet
            left += quiet - CELLS[p, l][0]
        before.append(f"{silent} of {total} ({100 * silent / total:.0f}%)")
        after.append(f"{left} of {total} ({100 * left / total:.0f}%)")
    line("After the language's own checks", *before)
    line("After the written checks as well", *after)

    print("\n### Levels claimed\n")
    line("Level", *[NAMES[l] for l in LANGUAGES])
    line("---", "---", "---")
    claims = {l: collections.Counter() for l in LANGUAGES}
    for p in PROGRAMS:
        for l in LANGUAGES:
            text = (FOLDER / f"runs/{p}-{l}/CLAIMS.tsv").read_text()
            claims[l].update(re.findall(r"^[VC]\d+\t(\w+)", text, re.M))
    for level in LEVELS:
        line(f"`{level}`", *[claims[l][level] for l in LANGUAGES])

    print("\n### By kind of mistake, all programs together\n")
    line("Mistake", *[NAMES[l] for l in LANGUAGES])
    line("---", "---", "---")
    for kind in planted.KINDS:
        cells = []
        for l in LANGUAGES:
            mine = [r for r in ROWS if r["language"] == l and r.get("kind") == kind and r["outcome"] != "line gone"]
            cells.append(f"{sum(r['outcome'] != 'quiet' for r in mine)} of {len(mine)}")
        line(kind, *cells)


if __name__ == "__main__":
    main()
