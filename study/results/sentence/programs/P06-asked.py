#!/usr/bin/env python3
"""Per-protein physicochemical summary for a FASTA file.

Usage: ./run proteins.fasta

Writes a tab-separated table to stdout:
    id  length  weight  gravy  aromaticity  extinction

Warnings about odd (but not fatal) input go to stderr.
If the file is damaged, nothing is written to stdout, the problem is
reported on stderr, and the exit status is 1.
"""

import io
import sys

from Bio import SeqIO
from Bio.SeqUtils.ProtParam import ProteinAnalysis

STANDARD = set("ACDEFGHIKLMNPQRSTVWY")


class DamagedFile(Exception):
    pass


def warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def read_text(path):
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        raise DamagedFile(f"cannot read {path!r}: {exc.strerror}") from exc
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise DamagedFile(f"file is not valid UTF-8 text (byte offset {exc.start})") from exc
    if "\x00" in text:
        raise DamagedFile("file contains NUL bytes; it is probably binary or corrupted")
    if "\r" in text:
        warn("file has Windows (CRLF) or old Mac (CR) line endings; handled")
    if text.strip() == "":
        raise DamagedFile("file is empty")
    return text


def check_structure(text):
    """Check the raw text before parsing: sequence data before the first header, etc."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    first = next(i for i, ln in enumerate(lines) if ln.strip() != "")
    if not lines[first].startswith(">"):
        raise DamagedFile(
            f"line {first + 1} is not a FASTA header (must start with '>'): {lines[first][:60]!r}"
        )
    for i, ln in enumerate(lines):
        if ln.startswith(">") or ln.strip() == "":
            continue
        if ln != ln.strip():
            warn(f"line {i + 1} has leading or trailing whitespace; stripped")
        if any(c in ln for c in " \t"):
            warn(f"line {i + 1} has embedded spaces or tabs; removed")
    return text


def parse_records(text):
    try:
        records = list(SeqIO.parse(io.StringIO(text), "fasta"))
    except ValueError as exc:
        raise DamagedFile(f"FASTA parsing failed: {exc}") from exc
    if not records:
        raise DamagedFile("no FASTA records found")
    return records


def clean_record(rec):
    """Return (id, sequence) after checks; raise DamagedFile if unusable."""
    rid = rec.id.strip()
    if not rid or rid == ">" :
        raise DamagedFile("a record has an empty identifier (header is just '>')")
    seq = str(rec.seq).upper()
    if seq != str(rec.seq):
        warn(f"{rid}: lowercase residues converted to upper case")
    if seq == "":
        raise DamagedFile(f"record {rid!r} has no sequence")
    if seq.endswith("*"):
        seq = seq[:-1]
        warn(f"{rid}: trailing stop codon '*' removed")
        if seq == "":
            raise DamagedFile(f"record {rid!r} contains only a stop codon")
    if "*" in seq:
        raise DamagedFile(f"record {rid!r} has an internal stop codon '*' (probably a translated gene, or corrupt)")
    bad = sorted({c for c in seq if c not in STANDARD})
    if bad:
        raise DamagedFile(
            f"record {rid!r} has non-standard or invalid residue letter(s) {''.join(bad)}; "
            "weight and other values cannot be computed reliably"
        )
    return rid, seq


def analyse(rid, seq):
    pa = ProteinAnalysis(seq)
    n_cys = seq.count("C")
    if n_cys % 2 == 1:
        warn(f"{rid}: odd number of cysteines ({n_cys}); one is unpaired and is not counted in the extinction coefficient")
    # molar_extinction_coefficient() returns (reduced, cystines-paired); cysteines assumed paired.
    _, ext_paired = pa.molar_extinction_coefficient()
    return {
        "id": rid,
        "length": len(seq),
        "weight": pa.molecular_weight(),
        "gravy": pa.gravy(),
        "aromaticity": pa.aromaticity(),
        "extinction": ext_paired,
    }


def main(argv):
    if len(argv) != 2:
        print("usage: ./run FILE.fasta", file=sys.stderr)
        return 2
    path = argv[1]
    try:
        text = read_text(path)
        check_structure(text)
        records = parse_records(text)
        cleaned = [clean_record(r) for r in records]
    except DamagedFile as exc:
        print(f"error: {path} looks damaged: {exc}. No results written.", file=sys.stderr)
        return 1

    seen = {}
    for rid, _ in cleaned:
        seen[rid] = seen.get(rid, 0) + 1
    for rid, count in seen.items():
        if count > 1:
            warn(f"identifier {rid!r} appears {count} times")

    rows = [analyse(rid, seq) for rid, seq in cleaned]
    out = ["id\tlength\tweight\tgravy\taromaticity\textinction"]
    for r in rows:
        out.append(
            f"{r['id']}\t{r['length']}\t{r['weight']:.2f}\t{r['gravy']:.4f}"
            f"\t{r['aromaticity']:.4f}\t{r['extinction']}"
        )
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
