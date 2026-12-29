#!/usr/bin/env python3
"""Find open reading frames (ATG ... stop) on both strands of a genome FASTA file.

Usage: ./run GENOME.fasta MIN_LENGTH

Output is tab-separated, one ORF per line:
    id  strand  start  end  length  protein
Coordinates are 1-based and inclusive on the forward sequence, start <= end on
both strands. The strand column gives the reading direction.
See ASSUMPTIONS.md for the decisions made where the request was open.
"""

import re
import sys

from Bio import SeqIO
from Bio.Seq import Seq

START_CODON = "ATG"
STOP_CODONS = frozenset({"TAA", "TAG", "TGA"})
HEADER = "id\tstrand\tstart\tend\tlength\tprotein"
USAGE = "usage: ./run GENOME.fasta MIN_LENGTH"


def clean_sequence(text):
    """Upper-case the sequence and map every non-ACGT character to N."""
    return re.sub(r"[^ACGT]", "N", text.upper())


def find_orf_spans(seq):
    """Return 0-based half-open (start, end) spans of ORFs on one strand string.

    Each of the three reading frames is scanned separately. An ORF starts at the
    first ATG after the previous stop codon in that frame (so it is the longest
    ORF ending at that stop) and runs up to and including the next stop codon.
    ORFs with no stop codon before the end of the sequence are dropped.
    """
    spans = []
    n = len(seq)
    for frame in range(3):
        start = None
        for i in range(frame, n - 2, 3):
            codon = seq[i:i + 3]
            if start is None:
                if codon == START_CODON:
                    start = i
            elif codon in STOP_CODONS:
                spans.append((start, i + 3))
                start = None
    spans.sort()
    return spans


def orfs_in_sequence(text, min_length):
    """Return ORF rows (strand, start, end, length, protein) for one sequence.

    Rows are ordered by genomic position: plus strand first, then minus strand.
    `length` is the protein length in amino acids, not counting the stop.
    """
    seq = clean_sequence(text)
    n = len(seq)
    rows = []

    for a, b in find_orf_spans(seq):
        protein = str(Seq(seq[a:b - 3]).translate())
        if len(protein) >= min_length:
            rows.append(("+", a + 1, b, len(protein), protein))

    rc = str(Seq(seq).reverse_complement())
    for a, b in find_orf_spans(rc):
        protein = str(Seq(rc[a:b - 3]).translate())
        if len(protein) >= min_length:
            # rc[a:b] corresponds to forward 1-based positions n-b+1 .. n-a.
            rows.append(("-", n - b + 1, n - a, len(protein), protein))

    rows.sort(key=lambda r: (r[0] != "+", r[1]))
    return rows


def parse_args(argv):
    if len(argv) != 2:
        sys.exit(USAGE)
    path, limit_text = argv
    try:
        min_length = int(limit_text)
    except ValueError:
        sys.exit(f"error: MIN_LENGTH must be a whole number, got {limit_text!r}\n{USAGE}")
    if min_length < 0:
        sys.exit(f"error: MIN_LENGTH must not be negative, got {min_length}")
    return path, min_length


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path, min_length = parse_args(argv)

    print(HEADER)
    try:
        for record in SeqIO.parse(path, "fasta"):
            for strand, start, end, length, protein in orfs_in_sequence(
                str(record.seq), min_length
            ):
                print(f"{record.id}\t{strand}\t{start}\t{end}\t{length}\t{protein}")
    except (OSError, ValueError) as err:
        print(f"error: cannot read {path!r}: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
