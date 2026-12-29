"""Experiment E. See SENTENCE.md.

    python sentence.py sheet RESULTS    write sheet.md (to read) and key.json (not to open yet)
    python sentence.py report RESULTS   read verdicts.tsv (id, verdict, reason) and print the results
"""

import itertools
import json
import math
import pathlib
import random
import statistics
import sys

ARMS = ("plain", "asked")
what, folder = sys.argv[1], pathlib.Path(sys.argv[2])
runs = {(p.stem.split("-")[0], p.stem.split("-")[1]): json.loads(p.read_text()) for p in sorted(folder.glob("P*-*-1.json"))}
tasks = sorted({task for task, _ in runs})
assert len(runs) == 2 * len(tasks)


def to_read():
    for (task, arm), run in runs.items():
        for test in run["tests"]:
            if test["outcome"] in ("silent", "told?"):
                yield (task, arm, test["name"]), test, f"{test['input']} input: {test['name']}"
        for probe in run["probes"]:
            yield (task, arm, f"question {probe['question']}"), probe, f"probe, question {probe['question']}"


if what == "sheet":
    items = list(to_read())
    random.Random(29).shuffle(items)
    key, sheet = {}, []
    for number, (where, row, title) in enumerate(items, 1):
        key[number] = where
        sheet.append(f"## {number}. {where[0]}, {title}\n\nexit {row['exit']}\nstdout: {row['stdout'][:420]!r}\nstderr: {row.get('stderr', '')!r}\n")
        if row.get("want"):
            sheet[-1] += f"right:  {row['want'][:300]!r}\n"
    (folder / "sheet.md").write_text("\n".join(sheet))
    (folder / "key.json").write_text(json.dumps(key, indent=0))
    print(len(items), "to read")
    sys.exit()

key = {n: tuple(where) for n, where in json.loads((folder / "key.json").read_text()).items()}
verdicts = {key[line.split("\t")[0]]: line.split("\t")[1].strip() for line in (folder / "verdicts.tsv").read_text().splitlines()}
assert set(verdicts) == set(key.values()) and set(verdicts.values()) <= {"told", "silent", "right", "nothing"}

rows = {}
for (task, arm), run in runs.items():
    row = rows[task, arm] = dict.fromkeys(("damaged", "silent", "refused", "good", "good silent", "good refused", "right, with a message", "probes", "told"), 0)
    for test in run["tests"]:
        outcome = verdicts.get((task, arm, test["name"]), test["outcome"])
        if test["input"] == "good":
            row["good"] += 1
            row["good silent"] += outcome == "silent"
            row["good refused"] += outcome not in ("silent", "told", "right", "pass", "layout")
            row["right, with a message"] += outcome in ("pass", "layout", "right") and bool(test.get("stderr") or test.get("notes"))
        elif test["why"] != "arguments":
            row["damaged"] += 1
            row["silent"] += outcome == "silent"
            row["refused"] += outcome in ("pass", "messy")
    row["probes"] = len(run["probes"])
    row["told"] = sum(verdicts[task, arm, f"question {p['question']}"] == "told" for p in run["probes"])

print("| Task | " + " | ".join(f"{name}: {arm}" for name in ("Damaged files silent", "Damaged files refused", "Odd data told", "Good input silent", "Good input refused", "Right, with a message") for arm in ARMS) + " |")
print("|---|" + "---|" * 12)
pairs = (("silent", "damaged"), ("refused", "damaged"), ("told", "probes"), ("good silent", "good"), ("good refused", "good"), ("right, with a message", "good"))
for task in tasks:
    print(f"| {task} | " + " | ".join(f"{rows[task, arm][a]} of {rows[task, arm][b]}" for a, b in pairs for arm in ARMS) + " |")
total = lambda arm, name: sum(rows[task, arm][name] for task in tasks)
print("| **All** | " + " | ".join(f"{total(arm, a)} of {total(arm, b)}" for a, b in pairs for arm in ARMS) + " |")

share = {arm: [100 * rows[task, arm]["silent"] / rows[task, arm]["damaged"] for task in tasks] for arm in ARMS}
differences = [b - a for a, b in zip(share["plain"], share["asked"])]
mean, n = statistics.mean(differences), len(differences)
flips = [abs(sum(s * d for s, d in zip(signs, differences))) for signs in itertools.product((1, -1), repeat=n)]
p = sum(f >= abs(sum(differences)) - 1e-9 for f in flips) / len(flips)
half = 2.262 * statistics.stdev(differences) / math.sqrt(n)  # t for 9 degrees of freedom
assert n == 10
print(f"\nDamaged files silent, mean over tasks: plain {statistics.mean(share['plain']):.1f}%, asked {statistics.mean(share['asked']):.1f}%")
print(f"Asked minus plain: {mean:.1f} points (95% interval {mean - half:.1f} to {mean + half:.1f}); exact sign-flip p = {p:.3f}")
print("Tasks with fewer silent:", sum(d < 0 for d in differences), "more:", sum(d > 0 for d in differences), "the same:", sum(d == 0 for d in differences))
