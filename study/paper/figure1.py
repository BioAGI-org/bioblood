"""Draw figure 1 from the results: `uv run --with matplotlib python paper/figure1.py`."""

import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
FOLDER = ROOT / "results/sentence"
INK, SOFT = "#191919", "#666666"
ARMS = [("plain", "Request alone", "#f47230", -0.13), ("asked", "With the sentence", "#257de0", 0.13)]
NAMES = {
    "P01": "Trim and summarise reads", "P02": "Find open reading frames", "P03": "Check primers", "P04": "Search proteins", "P05": "Describe mutations",
    "P06": "Describe proteins", "P07": "Count reads by barcode", "P08": "Count codon usage", "P09": "Remove duplicates", "P10": "Cut with an enzyme",
}

key = {n: tuple(where) for n, where in json.loads((FOLDER / "key.json").read_text()).items()}
verdicts = {key[line.split("\t")[0]]: line.split("\t")[1].strip() for line in (FOLDER / "verdicts.tsv").read_text().splitlines()}
silent, total = {}, {}
for task in NAMES:
    for arm, *_ in ARMS:
        tests = [t for t in json.loads((FOLDER / f"{task}-{arm}-1.json").read_text())["tests"] if t["input"] != "good" and t["why"] != "arguments"]
        total[task] = len(tests)
        silent[task, arm] = sum(verdicts.get((task, arm, t["name"]), t["outcome"]) == "silent" for t in tests)
order = sorted(NAMES, key=lambda task: (silent[task, "plain"] / total[task], task))
print({arm: sum(silent[task, arm] for task in NAMES) for arm, *_ in ARMS}, "of", sum(total.values()))

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "svg.fonttype": "none"})
figure, axes = plt.subplots(figsize=(7.6, 4.4), dpi=200)
for arm, name, colour, shift in ARMS:
    share = [100 * silent[task, arm] / total[task] for task in order]
    places = [n - shift for n in range(len(order))]
    axes.scatter(share, places, s=58, color=colour, label=name, zorder=3, edgecolors="white", linewidths=1.2, clip_on=False)
    for x, y, task in zip(share, places, order):
        axes.text(x + 2, y, f"{silent[task, arm]} of {total[task]}", va="center", color=SOFT, fontsize=8)
axes.set_yticks(range(len(order)), [NAMES[task] for task in order], color=INK)
axes.set_xlim(-2, 100)
axes.set_xticks(range(0, 101, 25), [f"{x}%" for x in range(0, 101, 25)], color=SOFT)
axes.set_xlabel("Damaged-file tests that passed in silence", color=SOFT)
axes.grid(axis="both", color="#e6e6e6", linewidth=0.8)
axes.set_axisbelow(True)
axes.tick_params(length=0)
for side in axes.spines.values():
    side.set_visible(False)
axes.legend(frameon=False, loc="lower right", labelcolor=INK)
figure.tight_layout()
for kind in ("svg", "png"):
    figure.savefig(ROOT / f"paper/figure1.{kind}")
