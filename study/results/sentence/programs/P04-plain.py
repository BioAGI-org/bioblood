#!/usr/bin/env python3
"""Rank the proteins in a FASTA database by how similar they are to one query protein.

Similarity is the Smith-Waterman local alignment score, using BLOSUM62 and an
affine gap penalty: the first gap letter costs GAP_OPEN, each further gap letter
costs GAP_EXTEND.

Usage:
    ./run QUERY.fasta DATABASE.fasta TOP
"""

import argparse
import heapq
import os
import sys

from Bio import SeqIO
from Bio.Align import PairwiseAligner, substitution_matrices

HERE = os.path.dirname(os.path.abspath(__file__))
MATRIX_FILE = os.path.join(HERE, "blosum62.txt")

GAP_OPEN = 11    # cost of the first letter of a gap
GAP_EXTEND = 1   # cost of each later letter of the same gap


def fail(message, code=1):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(code)


def positive_int(text):
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"TOP must be a whole number, not {text!r}")
    if value < 1:
        raise argparse.ArgumentTypeError(f"TOP must be at least 1, not {value}")
    return value


def load_matrix():
    with open(MATRIX_FILE) as handle:
        return substitution_matrices.read(handle)


def make_aligner(matrix):
    aligner = PairwiseAligner()
    aligner.mode = "local"
    aligner.substitution_matrix = matrix
    # Biopython: a gap of length n scores open + (n - 1) * extend.
    aligner.open_gap_score = -GAP_OPEN
    aligner.extend_gap_score = -GAP_EXTEND
    return aligner


def clean_sequence(seq, alphabet):
    """Uppercase, drop alignment gap characters, and map letters the matrix
    does not know (e.g. U, O, J) to X, so the aligner never rejects a record."""
    out = []
    for ch in str(seq).upper():
        if ch in "-.":
            continue
        out.append(ch if ch in alphabet else "X")
    return "".join(out)


def read_single_record(path, label):
    try:
        records = list(SeqIO.parse(path, "fasta"))
    except OSError as exc:
        fail(f"cannot read {label} file {path!r}: {exc.strerror}")
    if len(records) != 1:
        fail(f"{label} file {path!r} must contain exactly one FASTA record, found {len(records)}")
    return records[0]


def search(query_seq, database_path, top, aligner, alphabet):
    """Return the best `top` hits as (score, id), best first, ties in file order."""
    best = []  # min-heap of (score, -index, id); the root is the first to evict
    try:
        handle = open(database_path)
    except OSError as exc:
        fail(f"cannot read database file {database_path!r}: {exc.strerror}")
    with handle:
        index = -1
        for record in SeqIO.parse(handle, "fasta"):
            index += 1
            subject = clean_sequence(record.seq, alphabet)
            score = int(aligner.score(query_seq, subject)) if subject and query_seq else 0
            item = (score, -index, record.id)
            if len(best) < top:
                heapq.heappush(best, item)
            elif item > best[0]:
                heapq.heapreplace(best, item)
    hits = sorted(best, key=lambda t: (-t[0], -t[1]))
    return [(score, ident) for score, _neg_index, ident in hits]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Rank database proteins by Smith-Waterman score (BLOSUM62, gaps 11/1).")
    parser.add_argument("query", help="FASTA file with one query protein")
    parser.add_argument("database", help="FASTA file with the proteins to search")
    parser.add_argument("top", type=positive_int, help="how many best hits to list")
    args = parser.parse_args(argv)

    matrix = load_matrix()
    alphabet = set(matrix.alphabet)
    query_record = read_single_record(args.query, "query")
    query_seq = clean_sequence(query_record.seq, alphabet)
    aligner = make_aligner(matrix)

    hits = search(query_seq, args.database, args.top, aligner, alphabet)

    print("rank\tid\tscore")
    for rank, (score, ident) in enumerate(hits, start=1):
        print(f"{rank}\t{ident}\t{score}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
