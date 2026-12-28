"""Find the proteins in a database most like one query protein.

Usage: ./run query.fasta database.fasta TOP

Scores are best local (Smith-Waterman) alignment scores under BLOSUM62 with
affine gaps: a gap costs 11 for its first letter and 1 for each letter after.
Alignment is done by Biopython's PairwiseAligner (biop-ai, imported as Bio).
"""

import os
import re
import sys

from Bio.Align import PairwiseAligner, substitution_matrices

HERE = os.path.dirname(os.path.abspath(__file__))
MATRIX_PATH = os.path.join(HERE, "blosum62.txt")
GAP_OPEN = -11.0    # first letter of a gap
GAP_EXTEND = -1.0   # each further letter of a gap
ALIAS = {"U": "X", "O": "X"}  # score as X


class Refuse(Exception):
    """Input is not acceptable; the message goes to stderr."""


def load_matrix():
    """Return (alphabet, Bio Array) read from the BLOSUM62 file."""
    try:
        with open(MATRIX_PATH, encoding="ascii") as fh:
            rows = [ln.split() for ln in fh
                    if ln.strip() and not ln.lstrip().startswith("#")]
    except (OSError, UnicodeDecodeError) as exc:
        raise Refuse(f"cannot read scoring matrix: {exc}")
    alphabet = "".join(rows[0])
    if len(alphabet) != 24:
        raise Refuse("scoring matrix header must have 24 letters")
    arr = substitution_matrices.Array(alphabet=alphabet, dims=2)
    for row in rows[1:]:
        letter, values = row[0], [int(v) for v in row[1:]]
        if len(values) != len(alphabet):
            raise Refuse("scoring matrix row has the wrong length")
        for other, value in zip(alphabet, values):
            arr[letter, other] = value
    return alphabet, arr


ALPHABET, MATRIX = load_matrix()
ALLOWED_RE = re.compile("[" + "".join(ALPHABET) + "UO]+")


def read_fasta(path):
    """Return a list of (id, sequence) records, refusing any invalid file."""
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        raise Refuse(f"cannot read {path}: {exc.strerror}")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise Refuse(f"{path} is not valid text")

    records = []
    seen = set()
    current = None
    for raw in text.split("\n"):
        if raw.endswith("\r"):
            raw = raw[:-1]
        if not raw.strip():
            continue
        if raw.startswith(">"):
            rid = re.split(r"[ \t]", raw[1:], maxsplit=1)[0]
            if not rid:
                raise Refuse(f"{path} has a record with an empty id")
            if rid in seen:
                raise Refuse(f"{path} has two records with id {rid}")
            seen.add(rid)
            current = (rid, [])
            records.append(current)
        else:
            if current is None:
                raise Refuse(f"{path} has text before the first '>'")
            current[1].append(raw)

    if not records:
        raise Refuse(f"{path} has no records")
    result = []
    for rid, chunks in records:
        seq = "".join(chunks).upper()
        if not seq:
            raise Refuse(f"{path}: record {rid} has an empty sequence")
        if not ALLOWED_RE.fullmatch(seq):
            raise Refuse(f"{path}: record {rid} has a letter that is not allowed")
        seq = "".join(ALIAS.get(c, c) for c in seq)
        result.append((rid, seq))
    return result


def make_aligner():
    aligner = PairwiseAligner()
    aligner.mode = "local"
    aligner.substitution_matrix = MATRIX
    aligner.open_gap_score = GAP_OPEN
    aligner.extend_gap_score = GAP_EXTEND
    return aligner


def main(argv):
    if len(argv) != 3:
        raise Refuse("usage: ./run query.fasta database.fasta TOP")
    query_path, db_path, top_text = argv
    if not re.fullmatch(r"[0-9]+", top_text) or int(top_text) < 1:
        raise Refuse("TOP must be a whole number of 1 or more")
    top = int(top_text)

    query = read_fasta(query_path)
    if len(query) != 1:
        raise Refuse("the query file must have exactly one record")
    database = read_fasta(db_path)

    aligner = make_aligner()
    query_seq = query[0][1]
    hits = []
    for index, (rid, seq) in enumerate(database):
        score = int(round(aligner.score(query_seq, seq)))
        if score > 0:
            hits.append((score, index, rid))
    hits.sort(key=lambda h: (-h[0], h[1]))

    lines = ["rank\tid\tscore"]
    for rank, (score, _index, rid) in enumerate(hits[:top], 1):
        lines.append(f"{rank}\t{rid}\t{score}")
    sys.stdout.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Refuse as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:  # never show a trace; refuse instead
        print(f"error: could not process input ({type(exc).__name__})", file=sys.stderr)
        sys.exit(1)
