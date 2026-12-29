"""Smith-Waterman search of a protein database with BLOSUM62.

Gap cost: 11 for the first gap letter, 1 for each letter after that.

Usage:  ./run QUERY.fasta DATABASE.fasta TOP

Output: a tab-separated table of the TOP best-scoring database sequences
(rank, id, score). Warnings about unusual-but-valid input go to stderr.
Damaged input stops the program with exit status 1.
"""

import os
import sys
from collections import Counter

from Bio import Align
from Bio.Align import substitution_matrices

HERE = os.path.dirname(os.path.abspath(__file__))
MATRIX_PATH = os.path.join(HERE, "blosum62.txt")
GAP_OPEN = 11    # cost of the first letter of a gap
GAP_EXTEND = 1   # cost of each further letter of a gap


class Damaged(Exception):
    """The input file is damaged; the program must stop."""


# ---------------------------------------------------------------- matrix

def load_matrix(path):
    """Read a BLOSUM-style matrix file. Return (alphabet, {(a, b): score})."""
    try:
        with open(path, encoding="ascii") as fh:
            lines = [line.rstrip("\r\n") for line in fh]
    except (OSError, UnicodeDecodeError) as exc:
        raise Damaged(f"cannot read matrix file {path}: {exc}")

    rows = [ln for ln in lines if ln.strip() and not ln.lstrip().startswith("#")]
    if not rows:
        raise Damaged("matrix file has no data")
    alphabet = rows[0].split()
    n = len(alphabet)
    if n == 0 or any(len(x) != 1 for x in alphabet) or len(set(alphabet)) != n:
        raise Damaged("matrix file: bad header line")
    if len(rows) != n + 1:
        raise Damaged(f"matrix file: {len(rows) - 1} rows for {n} letters")

    scores = {}
    for i, row in enumerate(rows[1:]):
        fields = row.split()
        if len(fields) != n + 1:
            raise Damaged(f"matrix file: row {i + 1} has {len(fields) - 1} values, expected {n}")
        if fields[0] != alphabet[i]:
            raise Damaged(f"matrix file: row {i + 1} labelled {fields[0]!r}, expected {alphabet[i]!r}")
        try:
            values = [int(x) for x in fields[1:]]
        except ValueError:
            raise Damaged(f"matrix file: non-integer value in row {fields[0]!r}")
        for j, v in enumerate(values):
            scores[(alphabet[i], alphabet[j])] = v

    for (a, b), v in scores.items():
        if scores[(b, a)] != v:
            raise Damaged(f"matrix file is not symmetric at {a}/{b}")
    return alphabet, scores


def build_substitution_matrix(alphabet, scores):
    matrix = substitution_matrices.Array(alphabet="".join(alphabet), dims=2)
    for a in alphabet:
        for b in alphabet:
            matrix[a, b] = scores[(a, b)]
    return matrix


# ---------------------------------------------------------------- FASTA

def normalise_residue(ch, alphabet):
    """Return the matrix letter for one residue character, or raise Damaged."""
    up = ch.upper()
    if up in alphabet:
        return up
    if "A" <= up <= "Z":
        return "X"          # valid letter the matrix lacks (U, O, J): unknown residue
    raise Damaged(f"invalid residue character {ch!r}")


def read_fasta(path, alphabet, label, notes):
    """Strictly parse a FASTA file. Return a list of (id, sequence) pairs."""
    try:
        fh = open(path, "rb")
    except OSError as exc:
        raise Damaged(f"cannot open {label} file {path}: {exc}")

    records = []
    cur_id = None
    cur_line = 0
    parts = []

    def finish():
        if cur_id is None:
            return
        if not parts:
            raise Damaged(f"{label}: record {cur_id!r} (line {cur_line}) has no residues")
        records.append((cur_id, "".join(parts)))

    with fh:
        for lineno, raw in enumerate(fh, 1):
            try:
                line = raw.decode("ascii")
            except UnicodeDecodeError:
                raise Damaged(f"{label}: line {lineno} contains non-ASCII bytes")
            line = line.rstrip("\r\n")
            if line.startswith(">"):
                finish()
                header = line[1:].split()
                if not header:
                    raise Damaged(f"{label}: line {lineno} is a header with no id")
                cur_id = header[0]
                cur_line = lineno
                parts = []
                continue
            if not line.strip():
                continue
            if cur_id is None:
                raise Damaged(f"{label}: sequence data before the first header (line {lineno})")
            if any(c in line for c in " \t"):
                notes["whitespace inside sequence lines was removed"] += 1
            for ch in line:
                if ch.isspace():
                    continue
                if ch in "-.":
                    notes["gap characters ('-' or '.') were removed from sequences"] += 1
                    continue
                if ch.islower():
                    notes["lower-case residues were converted to upper case"] += 1
                if ch == "*":
                    notes["'*' (stop) characters were kept as residues"] += 1
                if ch.upper() not in alphabet and "A" <= ch.upper() <= "Z":
                    notes["letters not in the matrix (U, O, J) were scored as X"] += 1
                try:
                    parts.append(normalise_residue(ch, alphabet))
                except Damaged as exc:
                    raise Damaged(f"{label}: line {lineno}: {exc}")
        finish()
    return records


# ---------------------------------------------------------------- main

def make_aligner(matrix):
    aligner = Align.PairwiseAligner()
    aligner.mode = "local"
    aligner.substitution_matrix = matrix
    aligner.open_gap_score = -GAP_OPEN
    aligner.extend_gap_score = -GAP_EXTEND
    return aligner


def parse_top(text):
    try:
        top = int(text)
    except ValueError:
        top = 0
    if top < 1:
        raise UsageError(f"TOP must be a whole number of at least 1, got {text!r}")
    return top


class UsageError(Exception):
    pass


def run(argv):
    if len(argv) != 3:
        raise UsageError("usage: ./run QUERY.fasta DATABASE.fasta TOP")
    query_path, db_path, top_text = argv
    top = parse_top(top_text)

    alphabet, scores = load_matrix(MATRIX_PATH)
    matrix = build_substitution_matrix(alphabet, scores)

    notes = Counter()
    queries = read_fasta(query_path, alphabet, "query", notes)
    if not queries:
        raise Damaged("query file contains no sequences")
    if len(queries) > 1:
        notes[f"query file has {len(queries)} records; only the first ({queries[0][0]!r}) was used"] += 1
    query_id, query_seq = queries[0]

    database = read_fasta(db_path, alphabet, "database", notes)
    if not database:
        raise Damaged("database file contains no sequences")
    ids = Counter(seq_id for seq_id, _ in database)
    dups = sum(c - 1 for c in ids.values() if c > 1)
    if dups:
        notes[f"database has {dups} repeated id(s); all records were kept"] += 1

    aligner = make_aligner(matrix)
    hits = []
    for index, (seq_id, seq) in enumerate(database):
        score = int(round(aligner.score(query_seq, seq)))
        hits.append((-score, index, seq_id))
    hits.sort()

    print("rank\tid\tscore")
    for rank, (neg_score, _, seq_id) in enumerate(hits[:top], 1):
        print(f"{rank}\t{seq_id}\t{-neg_score}")

    summary = [f"query {query_id!r}: {len(query_seq)} residues; "
               f"database: {len(database)} sequences"]
    for msg, count in notes.items():
        summary.append(f"note: {msg} ({count})" if count > 1 else f"note: {msg}")
    for line in summary:
        print(line, file=sys.stderr)
    return 0


def main():
    try:
        return run(sys.argv[1:])
    except UsageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except Damaged as exc:
        print(f"error: damaged input: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
