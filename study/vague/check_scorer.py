"""Check the scorer itself: a changed number or letter must be noticed, and a changed layout must not matter.

    TOOLS/py-lib/bin/python check_scorer.py
"""
import random
import re

from Bio import Restriction
from Bio.Seq import Seq
from score import agrees
from tests import build

rng = random.Random(1)
noticed = missed = 0
for task, tests in build().items():
    for t in tests:
        if t.bad:
            continue
        want = t.want[0]
        head = 0 if task in ("P01", "P09") else want.index("\n") + 1
        for other in (want.replace("\t", "   "), want.replace("\n", "\n\n"), want.rstrip("\n"), want.replace(",", ", "), want[head:]):
            assert any(agrees(other, w, task) for w in t.want), (task, t.name)
        for _ in range(40):
            # Change one digit before the last decimals, or one capital letter.
            places = [m.start() for m in re.finditer(r"\d(?![\d]*\t?\n?$)|[A-Z]", want[head:])]
            if not places:
                break
            at = head + rng.choice(places)
            new = rng.choice([c for c in ("0123456789" if want[at].isdigit() else "ACDEFGHIKLMNPQRSTVWY") if c != want[at]])
            changed = want[:at] + new + want[at + 1 :]
            if any(agrees(changed, w, task) for w in t.want):
                missed += 1
                line = want.count("\n", 0, at)
                print(task, t.name, repr(want.split("\n")[line][:70]), "->", repr(changed.split("\n")[line][:70])) if task not in ("P01", "P03") else None
            else:
                noticed += 1
print("changes noticed:", noticed, "not noticed:", missed)

for name in ("stop lost", "stop_lost", "stop-loss"):
    row = "codon\treference\tsample\tchange\teffect\n5\tTAA\tTAC\t*5Y\t"
    assert agrees(row + name + "\n", row + "stop_lost\n", "P05")
    assert not agrees(row + "missense\n", row + "stop_lost\n", "P05")

for t in build()["P10"]:  # The strand tests agree with biop-ai's own enzyme.
    if t.why == "erratum 1":
        sequence, shape = t.files["sequences.fasta"].split("\n")[1], t.args[3]
        cuts = [c - 1 for c in Restriction.BbvCI.search(Seq(sequence), linear=shape == "linear")]
        assert any(w.split("\n")[1].split("\t")[2] == ",".join(map(str, sorted(cuts))) for w in t.want), (t.name, cuts, t.want)
print("strand tests agree with Restriction.BbvCI")
