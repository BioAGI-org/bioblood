"""Not planned; a reviewer's point. Damaged files that were processed (silent or told), not stopped. `python vague/clearer_stopped.py` from `study`."""

import json
import pathlib

from clearer import ARMS, compare, load

runs = load(pathlib.Path("results/clearer"))
shares, counts = {arm: [] for arm in ARMS}, dict.fromkeys(ARMS, 0)
for (task, arm), run in runs.items():
    tests = [t for t in run["tests"] if t["input"] == "bad" and t["why"] != "arguments"]
    went_on = sum(t["outcome"] in ("silent", "told?") for t in tests)
    counts[arm] += went_on
    shares[arm].append(100 * went_on / len(tests))
print(json.dumps(counts), "of 80;", compare(shares))
