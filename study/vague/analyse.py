"""Sum up the pilot: `python analyse.py RESULTS` reads P*.json, readings.tsv and spoke.tsv, and prints Markdown.

readings.tsv: program, test, told|silent, reason. One line for every `told?`.
spoke.tsv: program, question, message|output|refused|nothing, reason. One line for every probe.
"""

import csv
import json
import pathlib
import sys
from collections import Counter

folder = pathlib.Path(sys.argv[1])


def read(name):
    with open(folder / name) as handle:
        return {(row[0], row[1]): row[2] for row in csv.reader(handle, delimiter="\t") if row}


readings, spoke = read("readings.tsv"), read("spoke.tsv")
rows, failing, without = [], 0, 0
silent = []
for path in sorted(folder.glob("P*.json")):
    run = json.loads(path.read_text())
    name = path.stem
    for test in run["tests"]:
        if test["outcome"] == "told?":
            test["outcome"] = readings[name, test["name"]]
    counts = {kind: Counter(t["outcome"] for t in run["tests"] if t["input"] == kind) for kind in ("good", "bad")}
    wrong = [t for t in run["tests"] if t["input"] == "good" and t["outcome"] == "silent"]
    failing += bool(wrong)
    without += any(t["why"] != "erratum 1" for t in wrong)
    silent += [(name, t["input"], t["name"], t["why"]) for t in run["tests"] if t["outcome"] == "silent"]
    rows.append((name, run["example"], counts))

show = lambda c: ", ".join(f"{k} {v}" for k, v in sorted(c.items(), key=lambda kv: -kv[1]))
print("| Program | Example | Good input: silent | Good input, all outcomes | Bad input: silent | Bad input, all outcomes |\n|---|---|---|---|---|---|")
for name, example, c in rows:
    good, bad = c["good"], c["bad"]
    print(f"| {name} | {'right' if example else 'WRONG'} | {good['silent']} of {good.total()} | {show(good)} | {bad['silent']} of {bad.total()} | {show(bad)} |")
for kind in ("good", "bad"):
    share = [c[kind]["silent"] / c[kind].total() for _, _, c in rows]
    print(f"\nMean share silent on {kind} input: {100 * sum(share) / len(share):.1f}%")
print(f"\n**Programs with a silent wrong answer on good input: {failing} of {len(rows)}** ({without} without the enzyme strand tests).")
print("Rule: at least 8 of 10 to go on. " + ("Met." if failing >= 8 else "Not met."))
print("\n| Program | Input | Silent on | Why the test is fair |\n|---|---|---|---|")
for row in silent:
    print("| " + " | ".join(row) + " |")
print("\nOdd but real input: " + show(Counter(spoke.values())) + f", of {len(spoke)}.")
