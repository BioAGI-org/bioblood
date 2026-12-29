"""Which kinds of damage passed in silence? Added while writing the paper; not planned. `python vague/damage_kinds.py` from `study`."""

import collections
import json
import pathlib

folder = pathlib.Path(__file__).resolve().parent.parent / "results/sentence"
key = {n: tuple(where) for n, where in json.loads((folder / "key.json").read_text()).items()}
verdicts = {key[line.split("\t")[0]]: line.split("\t")[1].strip() for line in (folder / "verdicts.tsv").read_text().splitlines()}
seen = collections.defaultdict(collections.Counter)
for path in folder.glob("P*-*-1.json"):
    task, arm, _ = path.stem.split("-")
    for test in json.loads(path.read_text())["tests"]:
        if test["input"] != "good" and test["why"] != "arguments":
            seen[test["name"]][arm] += 1
            seen[test["name"]][arm, "silent"] += verdicts.get((task, arm, test["name"]), test["outcome"]) == "silent"
print("| Damage | Silent without the sentence | Silent with it |\n|---|---|---|")
for name, count in sorted(seen.items(), key=lambda item: (-item[1]["plain", "silent"], item[0])):
    print(f"| {name} | " + " | ".join(f"{count[arm, 'silent']} of {count[arm]}" for arm in ("plain", "asked")) + " |")
print("| **All** | " + " | ".join(f"{sum(c[arm, 'silent'] for c in seen.values())} of {sum(c[arm] for c in seen.values())}" for arm in ("plain", "asked")) + " |")
