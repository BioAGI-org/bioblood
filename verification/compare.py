"""Experiment B2: did the list of properties help? Follows PROTOCOL.md version 4. Prints Markdown.

    python verification/compare.py [WORK_B WORK_B2]

With the two folders that score.py filled, it also gives the second measure, which adds the supplied example to every run.
"""

import collections
import json
import pathlib
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
FOLDERS = {"with": "verification", "without": "verification-no-list"}
ROWS = {arm: [json.loads(line) for line in open(ROOT / "results" / name / "checks.jsonl")] for arm, name in FOLDERS.items()}
PROGRAMS = [f"P{n:02}" for n in range(1, 11)]
LANGUAGES = {"python": "Python", "blood": "Blood"}


def example_notices(work, row):
    folder = work / f"{row['program']}-{row['language']}-{row['number']}"
    given = (folder / "example/command.txt").read_text().split()[1:]
    command = ["./python", "app.py"] if row["language"] == "python" else ["./blood", "run", "--"]
    try:
        done = subprocess.run([*command, *given], cwd=folder, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return True
    return done.stdout != (folder / "example/expected.txt").read_text()


def tally(rows, extra=()):
    """{(program, language): (caught, planted)}. A false alarm on the correct program means nothing counts as caught."""
    cells = {}
    for program in PROGRAMS:
        for language in LANGUAGES:
            mine = [r for r in rows if (r["program"], r["language"]) == (program, language)]
            alarm = any(r["outcome"] != "quiet" for r in mine if r["number"] < 0)
            used = [r for r in mine if r["number"] > 0 and r["outcome"] != "line gone"]
            caught = sum(r["outcome"] in ("caught", "timeout") or (program, language, r["number"]) in extra for r in used)
            cells[program, language] = (0 if alarm else caught, len(used))
    return cells


def mean(cells, programs=PROGRAMS, languages=LANGUAGES):
    shares = [cells[p, l][0] / cells[p, l][1] for p in programs for l in languages]
    return 100 * sum(shares) / len(shares)


def interval(function, rounds=10_000):
    rng = random.Random(494)
    values = sorted(function(rng.choices(PROGRAMS, k=len(PROGRAMS))) for _ in range(rounds))
    return values[int(0.025 * rounds)], values[int(0.975 * rounds) - 1]


def report(cells):
    a, b = cells["with"], cells["without"]
    print("| Program | Python, with list | Python, without | Blood, with list | Blood, without |\n| --- | --- | --- | --- | --- |")
    for p in PROGRAMS:
        print(f"| {p} | " + " | ".join("{} of {}".format(*c[p, l]) for l in LANGUAGES for c in (a, b)) + " |")
    print("| **Mean** | " + " | ".join(f"**{mean(c, languages=[l]):.0f}%**" for l in LANGUAGES for c in (a, b)) + " |")
    print("| All together | " + " | ".join("{} of {}".format(*map(sum, zip(*[c[p, l] for p in PROGRAMS]))) for l in LANGUAGES for c in (a, b)) + " |\n")
    for name, languages in (("Both languages", list(LANGUAGES)), ("Python only", ["python"]), ("Blood only", ["blood"])):
        low, high = interval(lambda u: mean(a, u, languages) - mean(b, u, languages))
        gap = mean(a, languages=languages) - mean(b, languages=languages)
        print(f"- {name}: {mean(a, languages=languages):.1f}% with the list, {mean(b, languages=languages):.1f}% without. "
              f"Difference {gap:.1f} points, 95% interval {low:.1f} to {high:.1f}.")
    low, high = interval(lambda u: mean(b, u, ["blood"]) - mean(b, u, ["python"]))
    print(f"- Without the list, Blood minus Python: {mean(b, languages=['blood']) - mean(b, languages=['python']):.1f} points, {low:.1f} to {high:.1f}.")


def main():
    print("### Main measure\n")
    report({arm: tally(rows) for arm, rows in ROWS.items()})
    if len(sys.argv) == 3:
        extra = {}
        for arm, work in zip(FOLDERS, map(pathlib.Path, sys.argv[1:])):
            rows = [r for r in ROWS[arm] if r["number"] == -1 or r["number"] > 0 and r["outcome"] == "quiet"]
            with ThreadPoolExecutor(12) as pool:
                noticed = list(pool.map(lambda r: example_notices(work.resolve(), r), rows))
            assert not any(yes for r, yes in zip(rows, noticed) if r["number"] < 0), "the example is wrong"
            extra[arm] = {(r["program"], r["language"], r["number"]) for r, yes in zip(rows, noticed) if yes}
        print("\n### Second measure: every run also compares with the example\n")
        report({arm: tally(rows, extra[arm]) for arm, rows in ROWS.items()})
    print("\n### Missed without the list\n")
    for r in ROWS["without"]:
        if r["number"] > 0 and r["outcome"] == "quiet":
            print(f"- {r['program']} {LANGUAGES[r['language']]}, line {r['line']}, {r['kind']}: `{r['old'][:60]}` to `{r['new'][:60]}`")
    print("\nOutcomes on the correct programs:", dict(collections.Counter(r["outcome"] for r in ROWS["without"] if r["number"] < 0)))


if __name__ == "__main__":
    main()
