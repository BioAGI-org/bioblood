#!/usr/bin/env python3
"""Protein property report for a FASTA file.

Usage:  ./run proteins.fasta

Writes a tab-separated table to stdout with one row per protein:
    id, length, weight (average Da), gravy (Kyte-Doolittle),
    aromaticity (F+W+Y fraction), extinction (M^-1 cm^-1 at 280 nm,
    cysteines assumed paired as cystines).

Odd-but-usable input produces warnings on stderr. A damaged file makes the
program stop: nothing is written to stdout, the reason goes to stderr and the
exit status is 1. See ASSUMPTIONS.md for the decisions behind these rules.
"""
import sys

from Bio.SeqUtils.ProtParam import ProteinAnalysis

STANDARD = set("ACDEFGHIKLMNPQRSTVWY")
AMBIGUOUS = set("XBZUO")  # valid IUPAC-style letters with no residue mass/KD value here
STOP = "*"
ALLOWED = STANDARD | AMBIGUOUS | {STOP}
NA = "NA"


class DamagedFile(Exception):
    """Raised when the input cannot be trusted as a protein FASTA file."""


def parse_fasta(text):
    """Parse and validate FASTA text.

    Returns (records, warnings). Each record is a dict with keys
    'id', 'line', 'seq' (residues, trailing stop removed, upper case).
    Raises DamagedFile on any structural or character-level damage.
    """
    warnings = []
    if text.startswith("\ufeff"):
        warnings.append("byte-order mark at start of file ignored")
        text = text[1:]

    records = []
    current = None
    crlf_lines = 0
    blank_lines = 0
    lowercase_records = set()

    lines = text.split("\n")
    if lines and lines[-1] == "":  # the newline that ends the last line is not a blank line
        lines.pop()
    for lineno, raw in enumerate(lines, 1):
        line = raw
        if line.endswith("\r"):
            crlf_lines += 1
            line = line[:-1]
        if line.strip() == "":
            blank_lines += 1
            continue
        if line.startswith(">"):
            header = line[1:].strip()
            if not header:
                raise DamagedFile(f"line {lineno}: header line has no identifier")
            current = {"id": header.split()[0], "line": lineno, "chunks": []}
            records.append(current)
            continue
        if current is None:
            raise DamagedFile(
                f"line {lineno}: sequence data before any '>' header (not a FASTA file?)"
            )
        seq = line.strip()
        if any(ch.isspace() for ch in seq):
            raise DamagedFile(f"line {lineno}: whitespace inside a sequence line")
        for ch in seq:
            if ch.islower():
                lowercase_records.add(current["id"])
                ch = ch.upper()
            if ch.upper() not in ALLOWED:
                raise DamagedFile(
                    f"line {lineno}: invalid character {ch!r} in sequence of '{current['id']}'"
                )
        current["chunks"].append((lineno, seq.upper()))

    if not records:
        raise DamagedFile("no FASTA records found (file empty or has no '>' header)")

    if crlf_lines:
        warnings.append(f"Windows (CRLF) line endings in {crlf_lines} line(s); handled")
    if blank_lines:
        warnings.append(f"{blank_lines} blank line(s) ignored")
    if lowercase_records:
        warnings.append(
            "lower-case residues converted to upper case in: "
            + ", ".join(sorted(lowercase_records))
        )

    out = []
    seen_ids = set()
    for rec in records:
        if not rec["chunks"]:
            raise DamagedFile(
                f"line {rec['line']}: record '{rec['id']}' has no sequence (truncated file?)"
            )
        if rec["id"] in seen_ids:
            warnings.append(f"duplicate identifier '{rec['id']}' (line {rec['line']})")
        seen_ids.add(rec["id"])

        seq = "".join(s for _, s in rec["chunks"])
        if seq.endswith(STOP):
            seq = seq[:-1]
        if STOP in seq:
            n = seq.count(STOP)
            warnings.append(
                f"'{rec['id']}': {n} internal stop codon(s) '*' removed before analysis"
            )
            seq = seq.replace(STOP, "")
        if not seq:
            raise DamagedFile(f"record '{rec['id']}' has no residues")

        ambiguous = sorted(set(seq) & AMBIGUOUS)
        if ambiguous:
            warnings.append(
                f"'{rec['id']}': ambiguous residue(s) {', '.join(ambiguous)} present; "
                "weight and gravy reported as NA"
            )
        ncys = seq.count("C")
        if ncys % 2:
            warnings.append(
                f"'{rec['id']}': odd number of cysteines ({ncys}); one is left unpaired"
            )
        out.append({"id": rec["id"], "line": rec["line"], "seq": seq, "ambiguous": bool(ambiguous)})
    return out, warnings


def analyse(rec):
    seq = rec["seq"]
    pa = ProteinAnalysis(seq)
    if rec["ambiguous"]:
        weight = NA
        gravy = NA
    else:
        weight = f"{pa.molecular_weight():.2f}"
        gravy = f"{pa.gravy():.4f}"
    aromaticity = f"{pa.aromaticity():.4f}"
    extinction = f"{pa.molar_extinction_coefficient()[1]:d}"
    return [rec["id"], str(len(seq)), weight, gravy, aromaticity, extinction]


def main(argv):
    if len(argv) != 2:
        print("usage: ./run FILE.fasta", file=sys.stderr)
        return 2
    path = argv[1]
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        print(f"error: cannot read {path}: {exc.strerror}", file=sys.stderr)
        return 2

    try:
        if not data:
            raise DamagedFile("file is empty")
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise DamagedFile(f"not a text file (bad byte at offset {exc.start})")
        records, warnings = parse_fasta(text)
        rows = [analyse(r) for r in records]
    except DamagedFile as exc:
        print(f"error: {path} looks damaged, stopping: {exc}", file=sys.stderr)
        return 1

    for w in warnings:
        print(f"warning: {path}: {w}", file=sys.stderr)
    print("\t".join(["id", "length", "weight", "gravy", "aromaticity", "extinction"]))
    for row in rows:
        print("\t".join(row))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
