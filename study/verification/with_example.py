"""Not in the protocol: added after seeing the results. For mistakes the agents' checks missed, also compare the program's
output with the example that every agent was given. Shows how much of the difference comes from that one simple step.

    python verification/with_example.py WORK      (the WORK folder that score.py filled)
"""

import json
import pathlib
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import analyse

work = pathlib.Path(sys.argv[1]).resolve()


def example_notices(row):
    folder = work / f"{row['program']}-{row['language']}-{row['number']}"
    given = (folder / "example/command.txt").read_text().split()[1:]
    command = ["./python", "app.py"] if row["language"] == "python" else ["./blood", "run", "--"]
    try:
        done = subprocess.run([*command, *given], cwd=folder, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return True
    return done.stdout != (folder / "example/expected.txt").read_text()


# A correct program must agree with its example, or this shows nothing.
controls = [row for row in analyse.ROWS if row["number"] == -1]
missed = [row for row in analyse.ROWS if row["number"] > 0 and row["outcome"] == "quiet"]
with ThreadPoolExecutor(12) as pool:
    assert not any(pool.map(example_notices, controls))
    noticed = list(pool.map(example_notices, missed))

caught = {key: cell[0] for key, cell in analyse.CELLS.items()}
for row, yes in zip(missed, noticed):
    caught[row["program"], row["language"]] += yes
analyse.SHARE.update({key: caught[key] / analyse.CELLS[key][1] for key in caught})
low, high = analyse.interval(lambda u: analyse.mean("blood", u) - analyse.mean("python", u))
for language in analyse.LANGUAGES:
    total = sum(n for (_, l), n in caught.items() if l == language)
    of = sum(cell[1] for (_, l), cell in analyse.CELLS.items() if l == language)
    print(f"{analyse.NAMES[language]}: {100 * analyse.mean(language):.0f}% ({total} of {of})")
print({f"{p} {l}": f"{n} of {analyse.CELLS[p, l][1]}" for (p, l), n in caught.items() if n < analyse.CELLS[p, l][1]})
print(f"Blood minus Python: {100 * (analyse.mean('blood') - analyse.mean('python')):.1f} points, 95% interval {100 * low:.1f} to {100 * high:.1f}")
