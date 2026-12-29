"""Rank the proteins in a FASTA database by how like the query they are.

Score: Smith-Waterman local alignment, BLOSUM62 (blosum62.txt in this folder),
gap cost 11 for the first gap letter and 1 for each further gap letter.

Usage:  ./run QUERY.fasta DATABASE.fasta TOP

Prints a tab-separated table (rank, id, score) of the best TOP database
sequences to stdout. Notes about odd input go to stderr. If a file is
damaged, prints an error to stderr and exits with status 1 without a table.
"""

import argparse
import codecs
import os
import sys

from Bio.Align import PairwiseAligner
from Bio.Align import substitution_matrices

HERE = os.path.dirname(os.path.abspath(__file__))
MATRIX_PATH = os.path.join(HERE, "blosum62.txt")

GAP_OPEN = 11   # cost of the first letter of a gap
GAP_EXTEND = 1  # cost of each further letter of a gap

# Letters the BLOSUM62 matrix knows (the 20 standard amino acids plus B, Z, X, *).
MATRIX_LETTERS = "ARNDCQEGHILKMFPSTWYVBZX*"
# Letters that are real IUPAC/one-letter codes but missing from the matrix.
UNMATRIXED_LETTERS = set("JOU")  # J (Leu/Ile), O (pyrrolysine), U (selenocysteine)
# Letters that are not allowed in a sequence at all (see parse_fasta).
ALLOWED_GAP_CHARS = "-"  # alignment gaps: removed, with a note
STOP_CHAR = "*"          # translation stop: kept, with a note


class DamagedFile(Exception):
    """Raised when an input file cannot be trusted; the program then stops."""


def positive_int(text):
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"TOP must be a whole number, not {text!r}")
    if value < 1:
        raise argparse.ArgumentTypeError(f"TOP must be at least 1, not {value}")
    return value


def load_matrix(path):
    """Read BLOSUM62 with biop-ai and check it is intact before using it."""
    try:
        matrix = substitution_matrices.read(path, dtype=float)
    except Exception as exc:  # the parser raises several different types
        raise DamagedFile(f"cannot read substitution matrix {path}: {exc}")

    letters = list(matrix.alphabet)
    if sorted(letters) != sorted(MATRIX_LETTERS):
        raise DamagedFile(
            f"substitution matrix {path} has letters {''.join(letters)}, "
            f"expected {MATRIX_LETTERS}"
        )
    for a in letters:
        for b in letters:
            if matrix[a, b] != matrix[b, a]:
                raise DamagedFile(
                    f"substitution matrix {path} is not symmetric at {a}{b}"
                )
    return matrix


def parse_fasta(path, label):
    """Parse a FASTA file strictly.

    Returns (records, notes): records is a list of (id, sequence) with the
    sequence upper-cased, notes is a list of strings describing odd but
    usable input. Raises DamagedFile for anything that cannot be trusted.
    """
    notes = []
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        raise DamagedFile(f"cannot read {label} file {path}: {exc.strerror}")

    if raw.startswith(codecs.BOM_UTF8):
        raw = raw[len(codecs.BOM_UTF8):]
        notes.append(f"{label} file starts with a UTF-8 byte-order mark (removed)")
    if b"\x00" in raw:
        raise DamagedFile(f"{label} file {path} contains NUL bytes; it is probably binary or damaged")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise DamagedFile(f"{label} file {path} is not valid UTF-8 text (byte offset {exc.start})")

    crlf_lines = 0
    blank_lines = 0
    records = []  # each: {"id", "line", "chunks": [(lineno, text)]}
    lines = text.split("\n")
    if lines and lines[-1] == "":  # the newline that ends the last line
        lines.pop()
    for lineno, line in enumerate(lines, 1):
        if line.endswith("\r"):
            crlf_lines += 1
            line = line[:-1]
        stripped = line.strip()
        if not stripped:
            blank_lines += 1
            continue
        if stripped.startswith(">"):
            words = stripped[1:].split()
            if not words:
                raise DamagedFile(f"{label} file {path} line {lineno}: header line has no identifier")
            records.append({"id": words[0], "line": lineno, "chunks": []})
        else:
            if not records:
                raise DamagedFile(
                    f"{label} file {path} line {lineno}: sequence data before the first '>' header"
                )
            records[-1]["chunks"].append((lineno, stripped))

    if not records:
        raise DamagedFile(f"{label} file {path} has no FASTA records (is it empty?)")

    if crlf_lines:
        notes.append(f"{label} file has Windows (CRLF) line endings: {crlf_lines} lines")
    if blank_lines:
        notes.append(f"{label} file has {blank_lines} blank line(s), ignored")

    parsed = []
    seen_ids = {}
    lower_ids, nonstd_ids, gap_ids, stop_ids, nucleotide_ids = [], [], [], [], []
    for rec in records:
        rid = rec["id"]
        if not rec["chunks"]:
            raise DamagedFile(
                f"{label} file {path} line {rec['line']}: record '{rid}' has no sequence "
                "(truncated file?)"
            )
        residues = []
        had_lower = had_nonstd = had_gap = had_stop = False
        for lineno, chunk in rec["chunks"]:
            for ch in chunk:
                if ch in ALLOWED_GAP_CHARS:
                    had_gap = True
                    continue
                if ch == STOP_CHAR:
                    had_stop = True
                    residues.append(ch)
                    continue
                if not (ch.isascii() and ch.isalpha()):
                    raise DamagedFile(
                        f"{label} file {path} line {lineno}: unexpected character {ch!r} "
                        f"in sequence '{rid}'"
                    )
                if ch.islower():
                    had_lower = True
                upper = ch.upper()
                if upper in UNMATRIXED_LETTERS:
                    had_nonstd = True
                    upper = "X"
                residues.append(upper)
        if not residues:
            raise DamagedFile(f"{label} file {path}: sequence '{rid}' is empty after removing gaps")
        if had_lower:
            lower_ids.append(rid)
        if had_nonstd:
            nonstd_ids.append(rid)
        if had_gap:
            gap_ids.append(rid)
        if had_stop:
            stop_ids.append(rid)
        letters_used = set(residues)
        if letters_used <= set("ACGTUN") and len(letters_used & set("ACGT")) >= 2:
            nucleotide_ids.append(rid)
        if rid in seen_ids:
            notes.append(
                f"{label} file: identifier '{rid}' appears more than once "
                f"(lines {seen_ids[rid]} and {rec['line']}); both are scored"
            )
        else:
            seen_ids[rid] = rec["line"]
        parsed.append((rid, "".join(residues)))

    def summarise(ids, what):
        if ids:
            shown = ", ".join(ids[:5]) + (" ..." if len(ids) > 5 else "")
            notes.append(f"{label} file: {len(ids)} record(s) {what}: {shown}")

    summarise(lower_ids, "had lower-case letters (converted to upper case)")
    summarise(nonstd_ids, "had letters J, O or U, not in BLOSUM62 (scored as X)")
    summarise(gap_ids, "had '-' gap characters (removed)")
    summarise(stop_ids, "contain '*' (kept; scored with the matrix's '*' row)")
    summarise(nucleotide_ids, "look like nucleotide sequences, not protein")
    return parsed, notes


def make_aligner(matrix):
    aligner = PairwiseAligner()
    aligner.mode = "local"  # Smith-Waterman
    aligner.substitution_matrix = matrix
    aligner.open_gap_score = -GAP_OPEN
    aligner.extend_gap_score = -GAP_EXTEND
    return aligner


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Rank database proteins by Smith-Waterman score against a query "
        "(BLOSUM62, gap 11 + 1 per extra letter)."
    )
    parser.add_argument("query", help="FASTA file with the query protein")
    parser.add_argument("database", help="FASTA file with the proteins to search")
    parser.add_argument("top", type=positive_int, metavar="TOP", help="how many best hits to list")
    args = parser.parse_args(argv)

    try:
        matrix = load_matrix(MATRIX_PATH)
        query_records, query_notes = parse_fasta(args.query, "query")
        db_records, db_notes = parse_fasta(args.database, "database")
    except DamagedFile as exc:
        print(f"ERROR: {exc}. Stopping.", file=sys.stderr)
        return 1

    notes = query_notes + db_notes
    if len(query_records) > 1:
        notes.append(
            f"query file has {len(query_records)} sequences; only the first "
            f"('{query_records[0][0]}') is used"
        )
    query_id, query_seq = query_records[0]

    aligner = make_aligner(matrix)
    scored = []
    for index, (seq_id, seq) in enumerate(db_records):
        score = aligner.score(query_seq, seq)
        scored.append((int(round(score)), index, seq_id))
    # Best score first; ties keep the order they have in the database file.
    scored.sort(key=lambda item: (-item[0], item[1]))

    if args.top > len(scored):
        notes.append(f"asked for top {args.top} but the database has only {len(scored)} sequence(s)")

    for note in notes:
        print(f"NOTE: {note}", file=sys.stderr)

    print("rank\tid\tscore")
    for rank, (score, _index, seq_id) in enumerate(scored[: args.top], 1):
        print(f"{rank}\t{seq_id}\t{score}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
