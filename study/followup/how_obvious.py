"""Added after the second review. Which silent mistakes does each kind of check catch: the obvious ones or the rare ones?"""

import json
import pathlib
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "verification")]
from compare import ROWS

load = lambda name: [json.loads(line) for line in open(ROOT / "results" / name)]
key = lambda r: (r["language"], r.get("program") or r["unit"], r["number"])
tests = {key(r): r["outcomes"] for r in load("planted/mistakes.jsonl")}
example = {key(r): r["noticed"] for r in load("followup/example_only.jsonl")}
caught = {arm: {key(r): r["outcome"] != "quiet" for r in rows if r["number"] > 0} for arm, rows in ROWS.items()}


def share_failed(k):
    """The share of hidden tests on good input that go wrong, in any way."""
    good = {name: n for name, n in tests[k].items() if name.startswith("valid")}
    return 1 - good.get("valid pass", 0) / sum(good.values())


groups = {
    "over half of the tests on good input": lambda x: x > 0.5,
    "a quarter to a half": lambda x: 0.25 < x <= 0.5,
    "a quarter or fewer": lambda x: 0 < x <= 0.25,
    "none, only bad input is affected": lambda x: x == 0,
}
print("| The mistake breaks | Mistakes | One example | Agents with the list | Agents without |\n| --- | --- | --- | --- | --- |")
for name, test in groups.items():
    ks = [k for k in example if test(share_failed(k))]
    print(f"| {name} | {len(ks)} | {sum(example[k] for k in ks)} | {sum(caught['with'][k] for k in ks)} | {sum(caught['without'][k] for k in ks)} |")
good = [k for k in example if share_failed(k) > 0]
print(f"\nGood input affected: {len(good)}; caught with the list {sum(caught['with'][k] for k in good)}, without {sum(caught['without'][k] for k in good)}")
for yes in (True, False):
    print(f"Median share of good-input tests broken, example {'catches' if yes else 'misses'}: {statistics.median(share_failed(k) for k in example if example[k] == yes):.0%}")
