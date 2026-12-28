"""Added after review. How many of the silent mistakes does the supplied worked example catch by itself, with no agent?

    python followup/example_only.py WORK      (the folder that verification/score.py filled for experiment B)
"""

import json
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "verification")]
from compare import LANGUAGES, PROGRAMS, ROWS, example_notices, interval, mean

work = pathlib.Path(sys.argv[1]).resolve()
rows = [r for r in ROWS["with"] if r["number"] > 0 or r["number"] == -1]
with ThreadPoolExecutor(16) as pool:
    noticed = list(pool.map(lambda r: example_notices(work, r), rows))
assert not any(yes for r, yes in zip(rows, noticed) if r["number"] < 0)
cells = {(p, l): [0, 0] for p in PROGRAMS for l in LANGUAGES}
with open(ROOT / "results/followup/example_only.jsonl", "w") as file:
    for r, yes in zip(rows, noticed):
        if r["number"] > 0:
            cells[r["program"], r["language"]][0] += yes
            cells[r["program"], r["language"]][1] += 1
            file.write(json.dumps({k: r[k] for k in ("program", "language", "number")} | {"noticed": yes}) + "\n")
print("| Program | Python | Blood |\n| --- | --- | --- |")
for p in PROGRAMS:
    print(f"| {p} | " + " | ".join("{} of {}".format(*cells[p, l]) for l in LANGUAGES) + " |")
print("| **Mean** | " + " | ".join(f"**{mean(cells, languages=[l]):.0f}%**" for l in LANGUAGES) + " |")
print("| All together | " + " | ".join("{} of {}".format(*map(sum, zip(*[cells[p, l] for p in PROGRAMS]))) for l in LANGUAGES) + " |")
print(f"\nBoth languages: {mean(cells):.1f}%, 95% interval {interval(lambda u: mean(cells, u))}")
