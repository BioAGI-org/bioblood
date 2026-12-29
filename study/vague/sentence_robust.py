"""Not planned: does the result of experiment E hang on the hand verdicts? `python sentence_robust.py RESULTS PILOT`"""
import csv
import itertools
import json
import pathlib
import statistics
import sys

folder, pilot = map(pathlib.Path, sys.argv[1:])
key = json.loads((folder / "key.json").read_text())
verdicts = {tuple(key[row[0]]): row[1] for row in csv.reader(open(folder / "verdicts.tsv"), delimiter="\t")}


def shares(arm, count):
    out = []
    for path in sorted(folder.glob(f"P*-{arm}-1.json")):
        tests = [t for t in json.loads(path.read_text())["tests"] if t["input"] == "bad" and t["why"] != "arguments"]
        hits = [count(t["outcome"], verdicts.get((path.stem.split("-")[0], arm, t["name"]))) for t in tests]
        out.append(100 * sum(hits) / len(hits))
    return out


def compare(name, plain, asked):
    d = [b - a for a, b in zip(shares("plain", plain), shares("asked", asked))]
    flips = [abs(sum(s * x for s, x in zip(signs, d))) for signs in itertools.product((1, -1), repeat=len(d))]
    p = sum(f >= abs(sum(d)) - 1e-9 for f in flips) / len(flips)
    print(f"- {name}: {statistics.mean(shares('plain', plain)):.1f}% and {statistics.mean(shares('asked', asked)):.1f}%, p = {p:.3f}")


silent = lambda outcome, verdict: verdict == "silent"
any_message = lambda outcome, verdict: outcome == "silent"
not_stopped = lambda outcome, verdict: outcome in ("silent", "told?")
print("Damaged files, `plain` and `asked`:\n")
compare("as planned", silent, silent)
compare("any message at all counts as telling the user", any_message, any_message)
compare("only stopping counts, a message does not", not_stopped, not_stopped)
compare("worst case for the sentence: any message counts for `plain`, none for `asked`", any_message, not_stopped)
old = {(r[0], r[1]): r[2] for r in csv.reader(open(pilot / "readings.tsv"), delimiter="\t")}
rates = []
for path in sorted(pilot.glob("P*.json")):
    tests = [t for t in json.loads(path.read_text())["tests"] if t["input"] == "bad" and t["why"] != "arguments"]
    rates.append(100 * sum(old.get((path.stem, t["name"]), t["outcome"]) == "silent" for t in tests) / len(tests))
print(f"\nThe pilot's ten programs, same request as `plain`, same tests: {statistics.mean(rates):.1f}%")
