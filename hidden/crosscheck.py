"""Compare reference.py with biop-ai, parasail and BioBlood wherever they do the same calculation.

    uv run --no-project --with-editable BIOP_AI --with parasail python hidden/crosscheck.py BIOBLOOD
"""
import random
import sys

import parasail
from Bio import Align, Restriction
from Bio.Align import substitution_matrices
from Bio.Data import CodonTable
from Bio.Seq import Seq, reverse_complement, translate
from Bio.SeqUtils import GC123, MeltingTemp, gc_fraction, molecular_weight, nt_search
from Bio.SeqUtils.ProtParam import ProteinAnalysis

import reference as r

sys.path.insert(0, sys.argv[1] + "/cabi")
import bioblood

random.seed(7)
pick = lambda letters, n: "".join(random.choices(letters, k=n))
cells = lambda text: [line.split("\t") for line in text.splitlines()[1:]]
AMINO = "ACDEFGHIKLMNPQRSTVWY"

for _ in range(300):  # P03
    p = pick("ACGT", random.randint(8, 40))
    if random.random() < 0.3:
        p += reverse_complement(p)
    row = cells(r.p03(f"x\t{p}\n"))[0]
    same = p == reverse_complement(p)
    assert abs(float(row[4]) - MeltingTemp.Tm_NN(p, selfcomp=same)) < 0.0051 and row[3] == ("yes" if same else "no")
    assert abs(float(row[2]) - 100 * gc_fraction(p)) < 0.0051
print("P03 Tm and GC match biop-ai: 300 primers")

aligner = Align.PairwiseAligner(mode="local", substitution_matrix=substitution_matrices.load("BLOSUM62"), open_gap_score=-11, extend_gap_score=-1)
for _ in range(250):  # P04
    a, b = pick(AMINO + "BZX*", random.randint(1, 90)), pick(AMINO + "BZX*", random.randint(1, 90))
    if random.random() < 0.6:
        b = a[: len(a) // 2] + b[:9] + a[len(a) // 2 + 3 :] or "A"
    score = r.smith_waterman(a, b)
    assert score == aligner.score(a, b) == parasail.sw_striped_sat(a, b, 11, 1, parasail.blosum62).score == bioblood.search(a, [b])[0]
print("P04 scores match biop-ai, parasail and BioBlood: 250 pairs")

for _ in range(200):  # P06
    s = pick(AMINO, random.randint(1, 300))
    row = cells(r.p06(f">x\n{s}\n"))[0]
    x = ProteinAnalysis(s)
    assert abs(float(row[2]) - molecular_weight(s, "protein")) < 0.0051 and abs(float(row[3]) - x.gravy()) < 0.000051
    assert abs(float(row[4]) - x.aromaticity()) < 0.000051 and int(row[5]) == x.molar_extinction_coefficient()[1]
print("P06 matches biop-ai: 200 proteins")

for number in ("1", "2", "11"):  # P05 and P08
    table = CodonTable.unambiguous_dna_by_id[int(number)]
    text = r.p08(">x\nNNN\n", number)
    for codon, amino, *_ in cells(text):
        assert amino == ("*" if codon in table.stop_codons else table.forward_table[codon])
print("P08 codes match biop-ai: 3 tables")

for _ in range(100):  # P02: every frame, cut into pieces at the stops
    s = pick("ACGTACGTACGTN", random.randint(3, 900))
    want = set()
    for strand, t in (("+", s), ("-", reverse_complement(s))):
        for frame in range(3):
            part = t[frame:]
            pieces = "".join(translate(part[i : i + 3]) if "N" not in part[i : i + 3] else "X" for i in range(0, len(part) - 2, 3)).split("*")
            at = frame
            for piece in pieces[:-1]:
                if "M" in piece:
                    start, end = at + 3 * piece.index("M"), at + 3 * len(piece) + 3
                    low, high = (start + 1, end) if strand == "+" else (len(s) - end + 1, len(s) - start)
                    want.add((strand, str(low), str(high), piece[piece.index("M") :]))
                at += 3 * len(piece) + 3
    assert {(a, b, c, p) for _, a, b, c, _, p in cells(r.p02(f">x\n{s}\n", "1"))} == want
print("P02 matches a second method using biop-ai's translate: 100 sequences")

for _ in range(200):  # P09 and P10
    s = pick("ACGTRYSWKMBDHVN", 50)
    assert r.opposite(s) == reverse_complement(s)
    t = pick("ACGT", random.randint(20, 400))
    for enzyme in (Restriction.EcoRI, Restriction.HaeIII, Restriction.HinfI, Restriction.AluI):
        for shape in ("linear", "circular"):
            row = cells(r.p10(f">x\n{t}\n", enzyme.site, str(enzyme.fst5), shape))[0]
            cuts = [] if row[2] == "-" else [int(c) for c in row[2].split(",")]
            assert cuts == sorted((c - 1) % len(t) for c in enzyme.search(Seq(t), linear=shape == "linear")), (t, enzyme, shape)
print("P09 and P10 match biop-ai's reverse_complement and Restriction: 200 sequences, 4 enzymes")
