"""Rank database protein sequences by Smith-Waterman local alignment score.

Usage: ./run QUERY.fasta DATABASE.fasta TOP

Scoring: BLOSUM62 (blosum62.txt, next to this file). Gap open cost 11 for the
first gap letter, 1 for each further gap letter (Biopython convention:
gap of length n costs 11 + (n - 1) * 1).
"""

import os
import sys

from Bio import SeqIO
from Bio.Align import PairwiseAligner
from Bio.Align import substitution_matrices

HERE = os.path.dirname(os.path.abspath(__file__))
MATRIX_FILE = os.path.join(HERE, "blosum62.txt")
GAP_OPEN = 11
GAP_EXTEND = 1


def usage_error(message):
    print(f"error: {message}", file=sys.stderr)
    print("usage: ./run QUERY.fasta DATABASE.fasta TOP", file=sys.stderr)
    sys.exit(2)


def read_fasta(path):
    try:
        records = list(SeqIO.parse(path, "fasta"))
    except (OSError, ValueError) as exc:
        usage_error(f"cannot read FASTA file {path}: {exc}")
    if not records:
        usage_error(f"no sequences found in {path}")
    return records


def main(argv):
    if len(argv) != 4:
        usage_error("expected 3 arguments")
    query_path, db_path, top_text = argv[1], argv[2], argv[3]

    try:
        top = int(top_text)
    except ValueError:
        usage_error(f"TOP must be a whole number, got {top_text!r}")
    if top < 1:
        usage_error(f"TOP must be at least 1, got {top}")

    query = read_fasta(query_path)[0]
    database = read_fasta(db_path)

    matrix = substitution_matrices.read(MATRIX_FILE)
    aligner = PairwiseAligner(mode="local")
    aligner.substitution_matrix = matrix
    aligner.open_gap_score = -GAP_OPEN
    aligner.extend_gap_score = -GAP_EXTEND

    alphabet = set(matrix.alphabet)

    def clean(seq):
        # Letters the matrix does not know (e.g. U, O, '-') become X, the
        # matrix's "unknown residue".
        return "".join(c if c in alphabet else "X" for c in seq.upper())

    query_seq = clean(str(query.seq))
    scored = []
    for index, record in enumerate(database):
        target_seq = clean(str(record.seq))
        score = aligner.score(query_seq, target_seq)
        scored.append((score, index, record.id))

    # Highest score first; ties keep database order.
    scored.sort(key=lambda item: (-item[0], item[1]))

    print("rank\tid\tscore")
    for rank, (score, _, record_id) in enumerate(scored[:top], start=1):
        print(f"{rank}\t{record_id}\t{int(score)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
