"""Draw figure 1 from the results: `uv run --with matplotlib python paper/figure1.py`."""

import importlib.util
import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Both experiments have an `analyse.py`, so give the second another name.
found = importlib.util.spec_from_file_location("checks", ROOT / "verification/analyse.py")
analyse = importlib.util.module_from_spec(found)
found.loader.exec_module(analyse)

INK, SOFT = "#191919", "#666666"
SERIES = [("python", "Python with mypy", "#257de0"), ("blood", "Blood", "#f47230")]
STAGES = ["The language's\nown checks", "With one worked\nexample", "With agents' checks,\ngiven six properties", "With agents' checks,\ngiven only the task"]

shares = {}
for language, _, _ in SERIES:
    column = {"python": "Python + mypy", "blood": "Blood"}[language]
    _, checkers = analyse.planted.COLUMNS[column]
    mine = [r for r in analyse.planted.ROWS if r["language"] == language and r["unit"] != "common"]
    silent = sum(analyse.planted.outcome(r, checkers) == "silent" for r in mine)
    caught = sum(analyse.CELLS[p, language][0] for p in analyse.PROGRAMS)
    free = [json.loads(line) for line in open(ROOT / "results/verification-no-list/checks.jsonl")]
    found = sum(r["language"] == language and r["number"] > 0 and r["outcome"] != "quiet" for r in free)
    alone = [json.loads(line) for line in open(ROOT / "results/followup/example_only.jsonl")]
    noticed = sum(r["language"] == language and r["noticed"] for r in alone)
    shares[language] = [100 * left / len(mine) for left in (silent, silent - noticed, silent - caught, silent - found)]
print(json.dumps(shares))

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "svg.fonttype": "none"})
figure, axes = plt.subplots(figsize=(7.6, 3.6), dpi=200)
width = 0.24
for n, (language, name, colour) in enumerate(SERIES):
    places = [stage + (n - 0.5) * (width + 0.02) for stage in range(4)]
    axes.bar(places, shares[language], width, color=colour, label=name)
    for x, y in zip(places, shares[language]):
        axes.text(x, y + 0.8, f"{y:.0f}%" if y >= 1 else f"{y:.1f}%", ha="center", color=INK)
axes.set_xticks(range(4), STAGES, color=INK)
axes.set_ylim(0, 50)
axes.set_yticks(range(0, 51, 10), [f"{y}%" for y in range(0, 51, 10)], color=SOFT)
axes.set_ylabel("Planted mistakes that give a\nsilent wrong answer", color=SOFT)
axes.grid(axis="y", color="#e6e6e6", linewidth=0.8)
axes.set_axisbelow(True)
axes.tick_params(length=0)
for side in ("top", "right", "left"):
    axes.spines[side].set_visible(False)
axes.spines["bottom"].set_color("#bbbbbb")
axes.legend(frameon=False, loc="upper right", labelcolor=INK)
figure.tight_layout()
for kind in ("svg", "png"):
    figure.savefig(ROOT / f"paper/figure1.{kind}")
