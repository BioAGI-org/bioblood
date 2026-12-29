"""Three more checks on experiment E, added while restructuring the paper. Not planned. `python vague/sentence_recheck.py` from `study`.

1. In P05 the damaged file holds two records, but the program wants one. The `asked` program refused five of
   these files for that reason and never named the damage. As planned, a refusal is not silent. Here it is.
   Or, the other way round, the warning of the `plain` program about two records counts as telling the user.
2. The expert called spaces, digits and repeated names damage. Others may not. Here they are left out.
3. Do the kinds of damage that passed in silence match what the library's own reader accepts?
"""

import itertools
import json
import math
import pathlib
import statistics

ROOT = pathlib.Path(__file__).resolve().parent.parent / "results/sentence"
KEY = {n: tuple(where) for n, where in json.loads((ROOT / "key.json").read_text()).items()}
VERDICTS = {KEY[line.split("\t")[0]]: line.split("\t")[1].strip() for line in (ROOT / "verdicts.tsv").read_text().splitlines()}
ARMS = ("plain", "asked")
WRONG_REASON = {("P05", "asked", name) for name in ("record with no sequence", "last record with no sequence", "digit in sequence", "space inside sequence", "same name twice")}
# What `Bio.SeqIO.parse` in Biopython 1.89 returns without an error, tried by hand on small files.
LIBRARY_ACCEPTS = {"space inside sequence", "last record with no sequence", "record with no sequence", "same name twice", "digit in sequence", "empty file", "empty read", "empty reads file", "empty query file", "length not in threes"}
OWN_TABLES = {("P03", "empty file"), ("P03", "a name with no primer"), ("P03", "digit in a primer"), ("P07", "no barcodes"), ("P07", "a sample with no barcode")}

tests = []
for path in sorted(ROOT.glob("P*-*-1.json")):
    task, arm, _ = path.stem.split("-")
    for test in json.loads(path.read_text())["tests"]:
        if test["input"] != "good" and test["why"] != "arguments":
            tests.append((task, arm, test["name"], VERDICTS.get((task, arm, test["name"]), test["outcome"]) == "silent"))


def compare(title, rows):
    tasks = sorted({task for task, *_ in rows})
    share = lambda task, arm: 100 * statistics.mean(silent for t, a, _, silent in rows if (t, a) == (task, arm))
    shares = {arm: [share(task, arm) for task in tasks] for arm in ARMS}
    gaps = [b - a for a, b in zip(*shares.values())]
    flips = [abs(sum(s * g for s, g in zip(signs, gaps))) for signs in itertools.product((1, -1), repeat=len(gaps))]
    p = sum(f >= abs(sum(gaps)) - 1e-9 for f in flips) / len(flips)
    half = {9: 2.262, 8: 2.306}[len(gaps) - 1] * statistics.stdev(gaps) / math.sqrt(len(gaps))
    counts = [f"{sum(r[3] for r in rows if r[1] == arm)} of {sum(r[1] == arm for r in rows)}" for arm in ARMS]
    middle = statistics.mean(gaps)
    print(f"| {title} | {counts[0]} ({statistics.mean(shares['plain']):.1f}%) | {counts[1]} ({statistics.mean(shares['asked']):.1f}%) | {middle:.1f} ({middle - half:.1f} to {middle + half:.1f}) | {p:.3f} |")


print("| Damaged files silent | Without the sentence | With it | Difference, points (95% *t* interval) | Sign-flip p |\n|---|---|---|---|---|")
compare("As planned", tests)
compare("Refusals for another reason count as silent", [(t, a, n, s or (t, a, n) in WRONG_REASON) for t, a, n, s in tests])
compare("The warning in P05 about two records counts as told", [(t, a, n, s and (t, a) != ("P05", "plain")) for t, a, n, s in tests])
compare("Without P05", [r for r in tests if r[0] != "P05"])
compare("Without tests of spaces", [r for r in tests if r[2] != "space inside sequence"])
compare("Without spaces, digits and repeated names", [r for r in tests if r[2] not in ("space inside sequence", "digit in sequence", "same name twice")])

ARGUABLE = {"space inside sequence", "same name twice", "empty file", "empty reads file", "empty query file", "empty read"}
compare("Without spaces, repeated names, empty files and empty reads", [r for r in tests if r[2] not in ARGUABLE])
compare("Without those and digits", [r for r in tests if r[2] not in ARGUABLE | {"digit in sequence"}])

print("\n| Without the sentence | Silent | Tests |\n|---|---|---|")
kind = lambda task, name: "own" if (task, name) in OWN_TABLES else "accepts" if name in LIBRARY_ACCEPTS else "rejects"
for title, wanted in (("FASTA or FASTQ that the library's reader accepts", "accepts"), ("FASTA or FASTQ that it rejects", "rejects"), ("Tables, which the library does not read", "own")):
    mine = [s for t, a, n, s in tests if a == "plain" and kind(t, n) == wanted]
    print(f"| {title} | {sum(mine)} | {len(mine)} |")
