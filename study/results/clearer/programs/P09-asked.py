#!/usr/bin/env python3
"""Remove duplicate nucleotide FASTA sequences, counting copies on either strand.

Two records are duplicates when their sequences are identical, or when one is the
reverse complement of the other (case-insensitive). The first occurrence is kept,
with its sequence unchanged, and its header is replaced by "ID size=N", where N is
the total number of copies (both strands) in the group.

Output (FASTA) goes to stdout, or to the file given with -o. Summary and any
oddities go to stderr. If the input is damaged, nothing is written to stdout and
the program exits with status 1.
"""

import argparse
import sys

from Bio.Seq import Seq  # biop-ai; used for reverse complement


class Damaged(Exception):
    """Raised when the input file is damaged or not nucleotide FASTA."""


# Upper-case IUPAC nucleotide codes (including U for RNA).
IUPAC = set("ACGTURYSWKMBDHVN")
ALLOWED = IUPAC | set(c.lower() for c in IUPAC)
UNAMBIGUOUS = set("ACGT")


class Record:
    def __init__(self, ident, line_no):
        self.ident = ident
        self.line_no = line_no
        self.parts = []
        self.seq = ""


def read_fasta(path, notes):
    """Parse the file strictly. Problems that stop the run raise Damaged.
    Oddities that do not stop the run are appended to `notes`."""
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        raise SystemExit(f"error: cannot read {path}: {exc.strerror}")

    if not data:
        raise Damaged("file is empty")
    if b"\x00" in data:
        raise Damaged("file contains NUL bytes (binary file?)")
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError as exc:
        raise Damaged(f"non-ASCII byte at file offset {exc.start}")

    if "\r\n" in text:
        notes.append("odd: Windows (CRLF) line endings; carriage returns removed")
    if not text.endswith("\n"):
        notes.append("odd: file does not end with a newline")

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # the newline that ends the last line

    records = []
    current = None
    for line_no, raw in enumerate(lines, start=1):
        line = raw[:-1] if raw.endswith("\r") else raw
        if line != line.rstrip():
            notes.append(f"odd: trailing whitespace on line {line_no}")
            line = line.rstrip()

        if line == "":
            notes.append(f"odd: blank line {line_no}")
            continue

        if line.startswith(">"):
            fields = line[1:].split()
            if not fields:
                raise Damaged(f"line {line_no}: header has no identifier")
            current = Record(fields[0], line_no)
            records.append(current)
            continue

        if current is None:
            raise Damaged(f"line {line_no}: sequence data before the first '>' header")
        bad = sorted(set(line) - ALLOWED)
        if bad:
            shown = " ".join(repr(c) for c in bad)
            raise Damaged(
                f"line {line_no}: characters that are not nucleotide codes: {shown}"
            )
        current.parts.append(line)

    if not records:
        raise Damaged("no '>' header lines found; not a FASTA file")

    for rec in records:
        if not rec.parts:
            raise Damaged(
                f"record '{rec.ident}' (line {rec.line_no}) has no sequence "
                "(truncated file?)"
            )
        rec.seq = "".join(rec.parts)
        rec.parts = None
        s = rec.seq
        if s.islower():
            notes.append(f"odd: record '{rec.ident}' is entirely lower case")
        elif not s.isupper():
            notes.append(f"odd: record '{rec.ident}' has mixed case")
        up = s.upper()
        if "U" in up and "T" in up:
            notes.append(f"odd: record '{rec.ident}' contains both T and U")
        if set(up) - UNAMBIGUOUS:
            codes = "".join(sorted(set(up) - UNAMBIGUOUS))
            notes.append(f"odd: record '{rec.ident}' has ambiguity/RNA codes: {codes}")
        if set(up) == {"N"}:
            notes.append(f"odd: record '{rec.ident}' is all N")

    ids = {}
    for rec in records:
        ids.setdefault(rec.ident, []).append(rec.line_no)
    for ident, where in ids.items():
        if len(where) > 1:
            notes.append(
                f"odd: identifier '{ident}' used by {len(where)} records "
                f"(lines {', '.join(map(str, where))})"
            )
    return records


def revcomp(seq_upper):
    return str(Seq(seq_upper).reverse_complement())


def deduplicate(records):
    """Return a list of groups, in order of first appearance.
    Each group is a dict: rep (Record), rep_seq (upper), count, opposite."""
    groups = {}
    order = []
    for rec in records:
        up = rec.seq.upper()
        # U is compared as T, so an RNA copy matches its DNA equivalent.
        norm = up.replace("U", "T")
        rc = revcomp(norm)
        key = min(norm, rc)
        if key not in groups:
            groups[key] = {"rep": rec, "rep_seq": norm, "count": 0, "opposite": 0}
            order.append(key)
        g = groups[key]
        g["count"] += 1
        if norm != g["rep_seq"]:
            g["opposite"] += 1
    return [groups[k] for k in order]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Remove duplicate FASTA sequences (both strands) and count copies."
    )
    parser.add_argument("fasta", help="input FASTA file")
    parser.add_argument("-o", "--output", help="write result to this file instead of stdout")
    args = parser.parse_args(argv)

    notes = []
    try:
        records = read_fasta(args.fasta, notes)
    except Damaged as exc:
        print(f"DAMAGED: {args.fasta}: {exc}. No output written.", file=sys.stderr)
        return 1

    groups = deduplicate(records)
    out_lines = []
    for g in groups:
        rep = g["rep"]
        out_lines.append(f">{rep.ident} size={g['count']}")
        out_lines.append(rep.seq)
    text = "\n".join(out_lines) + "\n"

    if args.output:
        with open(args.output, "w", encoding="ascii") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)

    removed = len(records) - len(groups)
    print(
        f"{len(records)} records read, {len(groups)} unique, {removed} duplicates removed",
        file=sys.stderr,
    )
    for g in groups:
        if g["count"] > 1:
            same = g["count"] - g["opposite"]
            print(
                f"  {g['rep'].ident}: {g['count']} copies "
                f"({same} same strand, {g['opposite']} opposite strand)",
                file=sys.stderr,
            )
    for n in notes:
        print(n, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
