"""Protein property report for a FASTA file.

For each record prints one tab-separated line:
    id  length  weight  gravy  aromaticity  extinction

Usage:  ./run proteins.fasta
"""

import sys

from Bio import SeqIO
from Bio.SeqUtils.ProtParam import ProteinAnalysis

HEADER = ["id", "length", "weight", "gravy", "aromaticity", "extinction"]

# The 20 standard residues; anything else (X, B, Z, U, O, ...) cannot be
# weighed or scored reliably, so such records are reported and skipped.
STANDARD = set("ACDEFGHIKLMNPQRSTVWY")


def clean_sequence(raw):
    """Upper-case the sequence and drop stop symbols ('*')."""
    return raw.upper().replace("*", "")


def analyse(seq):
    """Return (length, weight, gravy, aromaticity, extinction) for a clean sequence.

    Cysteines are assumed to be paired (disulfide bonds): each pair of Cys
    adds 125 M^-1 cm^-1 to the extinction coefficient; an odd leftover Cys
    contributes nothing.
    """
    pa = ProteinAnalysis(seq)  # average masses by default
    _, extinction = pa.molar_extinction_coefficient()  # second value = Cys paired
    return (
        len(seq),
        pa.molecular_weight(),
        pa.gravy(),  # Kyte-Doolittle
        pa.aromaticity(),
        extinction,
    )


def format_row(rec_id, values):
    length, weight, gravy, arom, ext = values
    return "\t".join(
        [
            rec_id,
            str(length),
            f"{weight:.2f}",
            f"{gravy:.4f}",
            f"{arom:.4f}",
            str(int(ext)),
        ]
    )


def main(argv):
    if len(argv) != 2:
        print("usage: ./run FILE.fasta", file=sys.stderr)
        return 2
    path = argv[1]
    try:
        records = list(SeqIO.parse(path, "fasta"))
    except FileNotFoundError:
        print(f"error: no such file: {path}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {path}: {exc}", file=sys.stderr)
        return 1

    if not records:
        print(f"error: no FASTA records in {path}", file=sys.stderr)
        return 1

    print("\t".join(HEADER))
    status = 0
    for rec in records:
        seq = clean_sequence(str(rec.seq))
        if not seq:
            print(f"error: {rec.id}: empty sequence, skipped", file=sys.stderr)
            status = 1
            continue
        bad = sorted(set(seq) - STANDARD)
        if bad:
            print(
                f"error: {rec.id}: non-standard residues {''.join(bad)}, skipped",
                file=sys.stderr,
            )
            status = 1
            continue
        print(format_row(rec.id, analyse(seq)))
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv))
