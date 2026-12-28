"""Added after review. Does the P10 reference find sites on the opposite strand? Compares it with biop-ai's Restriction.

    uv run --no-project --with-editable $BIOP_AI python followup/enzyme_strands.py
"""

import pathlib
import sys

from Bio import Restriction
from Bio.Seq import Seq, reverse_complement

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "hidden")]
import reference

print("| Enzyme | Site | Same on both strands | Cuts found by Biopython | Our reference |\n| --- | --- | --- | --- | --- |")
for enzyme in (Restriction.EcoRI, Restriction.HinfI, Restriction.BbvCI, Restriction.AciI):
    site = reverse_complement(enzyme.site)  # The site as it looks when it is on the other strand.
    sequence = "AAAACACATTTT" + site.replace("N", "C") + "AAGATTGATTACATTT"
    theirs = [cut - 1 for cut in enzyme.search(Seq(sequence))]
    ours = reference.p10(f">x\n{sequence}\n", enzyme.site, str(enzyme.fst5), "linear").split("\n")[1].split("\t")[2]
    print(f"| {enzyme} | {enzyme.site} | {'yes' if site == enzyme.site else 'no'} | {theirs} | {ours} |")
