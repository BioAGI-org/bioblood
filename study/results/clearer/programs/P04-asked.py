"""Rank database proteins by Smith-Waterman local alignment score.

Usage:  ./run QUERY.fasta DATABASE.fasta TOP

- Scoring: BLOSUM62 (blosum62.txt, next to this file).
- Gaps: open (first gap letter) = -11, each further gap letter = -1.
- Output: tab-separated "rank, id, score" for the best TOP hits with score > 0.
- Warnings about odd-but-usable input go to stderr.
- Damaged input (unreadable, not FASTA, empty records, illegal characters,
  broken matrix file, ...) stops the program with exit status 3 and no ranking.
"""

import argparse
import os
import sys

from Bio.Align import PairwiseAligner
from Bio.Align.substitution_matrices import Array

HERE = os.path.dirname(os.path.abspath(__file__))
MATRIX_FILE = os.path.join(HERE, "blosum62.txt")

GAP_OPEN = -11      # score for the first letter of a gap
GAP_EXTEND = -1     # score for each further letter of the same gap

# Characters allowed in a sequence line (after stripping whitespace at ends).
# Letters are case-folded; '*' (stop) is allowed but reported.
ALLOWED_CHARS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz*")

EXIT_DAMAGED = 3


class DamagedInput(Exception):
    """Raised when an input file is damaged; the program must stop."""


def warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def read_text(path, label):
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        raise DamagedInput(f"cannot read {label} file {path}: {exc}")
    if b"\x00" in raw:
        raise DamagedInput(f"{label} file {path} contains NUL bytes (binary data?)")
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError as exc:
        raise DamagedInput(f"{label} file {path} is not plain ASCII text: {exc}")
    if "\r" in text:
        warn(f"{label} file {path} has Windows (CRLF) line endings; handled")
        text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text


def load_matrix(path):
    """Read a NCBI-style substitution matrix file and check it."""
    text = read_text(path, "matrix")
    rows = [ln for ln in text.split("\n") if ln.strip() and not ln.startswith("#")]
    if not rows:
        raise DamagedInput(f"matrix file {path} has no data")
    alphabet = rows[0].split()
    if not alphabet or any(len(a) != 1 or not a.isalpha() and a != "*" for a in alphabet):
        raise DamagedInput(f"matrix file {path}: bad column header {alphabet!r}")
    if len(set(alphabet)) != len(alphabet):
        raise DamagedInput(f"matrix file {path}: duplicate column letters")
    n = len(alphabet)
    values = {}
    if len(rows) != n + 1:
        raise DamagedInput(f"matrix file {path}: expected {n} rows, found {len(rows) - 1}")
    for line, letter in zip(rows[1:], alphabet):
        fields = line.split()
        if fields[0] != letter:
            raise DamagedInput(f"matrix file {path}: row {fields[0]!r} where {letter!r} expected")
        if len(fields) != n + 1:
            raise DamagedInput(f"matrix file {path}: row {letter!r} has {len(fields) - 1} values, expected {n}")
        try:
            nums = [int(x) for x in fields[1:]]
        except ValueError:
            raise DamagedInput(f"matrix file {path}: non-integer value in row {letter!r}")
        for col, v in zip(alphabet, nums):
            values[(letter, col)] = v
    for (a, b), v in values.items():
        if values.get((b, a)) != v:
            raise DamagedInput(f"matrix file {path}: not symmetric at {a}{b}")
    matrix = Array(alphabet="".join(alphabet), dims=2)
    for (a, b), v in values.items():
        matrix[a, b] = v
    return matrix, set(alphabet)


def parse_fasta(path, label, matrix_alphabet):
    """Parse a FASTA file strictly. Returns list of (id, description, sequence, line_no)."""
    text = read_text(path, label)
    lines = text.split("\n")
    # A trailing newline gives a final empty element; that is normal.
    if lines and lines[-1] == "":
        lines.pop()

    records = []
    current = None  # dict with id, desc, chunks, line
    blank_lines = 0
    for lineno, raw in enumerate(lines, start=1):
        line = raw.strip()
        if line == "":
            blank_lines += 1
            continue
        if line.startswith(">"):
            header = line[1:].strip()
            if not header:
                raise DamagedInput(f"{label} file {path}, line {lineno}: header line has no identifier")
            parts = header.split(None, 1)
            current = {
                "id": parts[0],
                "desc": parts[1] if len(parts) > 1 else "",
                "chunks": [],
                "line": lineno,
            }
            records.append(current)
            continue
        if current is None:
            raise DamagedInput(
                f"{label} file {path}, line {lineno}: sequence data before any '>' header (not FASTA)"
            )
        bad = sorted({c for c in line if c not in ALLOWED_CHARS})
        if bad:
            raise DamagedInput(
                f"{label} file {path}, line {lineno}: illegal character(s) {' '.join(repr(c) for c in bad)}"
            )
        if " " in line or "\t" in line:
            raise DamagedInput(f"{label} file {path}, line {lineno}: whitespace inside sequence line")
        current["chunks"].append(line)

    if not records:
        raise DamagedInput(f"{label} file {path} contains no FASTA records")
    if blank_lines:
        warn(f"{label} file {path} has {blank_lines} blank line(s); ignored")

    out = []
    for rec in records:
        seq = "".join(rec["chunks"])
        if not seq:
            raise DamagedInput(
                f"{label} file {path}, line {rec['line']}: record '{rec['id']}' has no sequence (truncated?)"
            )
        if seq.upper() != seq and seq.lower() != seq:
            warn(f"{label} record '{rec['id']}' mixes upper and lower case; folded to upper")
        elif seq.islower():
            warn(f"{label} record '{rec['id']}' is lower case; folded to upper")
        seq = seq.upper()
        if "*" in seq:
            if seq.endswith("*") and seq.count("*") == 1:
                warn(f"{label} record '{rec['id']}' ends with a stop symbol '*'; removed")
                seq = seq[:-1]
            if "*" in seq:
                warn(f"{label} record '{rec['id']}' contains internal stop symbol '*'")
        if not seq:
            raise DamagedInput(f"{label} file {path}: record '{rec['id']}' is only a stop symbol")
        unknown = sorted({c for c in seq if c not in matrix_alphabet})
        if unknown:
            warn(
                f"{label} record '{rec['id']}' has letters not in the BLOSUM62 table "
                f"({' '.join(unknown)}); mapped to X"
            )
            seq = "".join(c if c in matrix_alphabet else "X" for c in seq)
        out.append((rec["id"], rec["desc"], seq, rec["line"]))
    return out


def check_ids(records, label):
    seen = {}
    for rid, _desc, seq, line in records:
        if rid in seen:
            warn(f"{label} identifier '{rid}' appears more than once (lines {seen[rid]} and {line})")
        else:
            seen[rid] = line
    seq_seen = {}
    for rid, _desc, seq, _line in records:
        if seq in seq_seen and seq_seen[seq] != rid:
            warn(f"{label} records '{seq_seen[seq]}' and '{rid}' have identical sequences")
        else:
            seq_seen.setdefault(seq, rid)


def positive_int(text):
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"TOP must be a whole number, got {text!r}")
    if value < 1:
        raise argparse.ArgumentTypeError(f"TOP must be at least 1, got {value}")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Rank database proteins by Smith-Waterman (BLOSUM62, gap open 11, extend 1)."
    )
    parser.add_argument("query", help="FASTA file with exactly one query protein")
    parser.add_argument("database", help="FASTA file with the database proteins")
    parser.add_argument("top", type=positive_int, help="how many best hits to list")
    args = parser.parse_args(argv)

    try:
        matrix, alphabet = load_matrix(MATRIX_FILE)
        queries = parse_fasta(args.query, "query", alphabet)
        if len(queries) != 1:
            raise DamagedInput(
                f"query file {args.query} has {len(queries)} records; exactly one is expected"
            )
        database = parse_fasta(args.database, "database", alphabet)
    except DamagedInput as exc:
        print(f"error: input is damaged: {exc}", file=sys.stderr)
        return EXIT_DAMAGED

    check_ids(database, "database")
    q_id, _q_desc, q_seq, _ = queries[0]

    aligner = PairwiseAligner()
    aligner.mode = "local"
    aligner.substitution_matrix = matrix
    aligner.open_gap_score = GAP_OPEN
    aligner.extend_gap_score = GAP_EXTEND

    scored = []
    for index, (rid, _desc, seq, _line) in enumerate(database):
        score = aligner.score(q_seq, seq)
        scored.append((score, index, rid))

    # Highest score first; ties keep database order.
    scored.sort(key=lambda t: (-t[0], t[1]))
    hits = [t for t in scored if t[0] > 0][: args.top]
    if not hits:
        warn("no database sequence has a positive alignment score with the query")

    print("rank\tid\tscore")
    for rank, (score, _index, rid) in enumerate(hits, start=1):
        print(f"{rank}\t{rid}\t{int(score)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
