#!/usr/bin/env python3
"""Remove duplicate sequences from a FASTA file, counting copies on either strand.

A record is a duplicate of another if its sequence is identical, or identical
to the other's reverse complement (case-insensitive).

stdout: the de-duplicated FASTA. Each kept record is written as
        >ID size=N
        SEQUENCE
        where N counts every copy in the file (both strands), and the sequence
        is the first occurrence as written. Output order = first appearance.
stderr: notes about odd-but-usable input, and a per-sequence copy summary.
        If the file is damaged, stdout is empty, the problems are listed on
        stderr, and the exit status is 1.
Exit status: 0 ok, 1 damaged file (stopped), 2 usage or I/O error.
"""
import sys

# IUPAC nucleotide codes (uppercase). Anything else is treated as damage.
IUPAC = "ACGTRYSWKMBDHVN"
UNAMBIGUOUS = set("ACGT")
COMPLEMENT = str.maketrans(IUPAC, "TGCAYRSWMKVHDBN")

EXIT_OK, EXIT_DAMAGED, EXIT_USAGE = 0, 1, 2
MAX_LISTED = 50  # cap on how many notes/problems are printed


def revcomp(seq):
    """Reverse complement of an uppercase IUPAC DNA string."""
    return seq.translate(COMPLEMENT)[::-1]


def parse(raw, damaged, odd):
    """Parse FASTA bytes. Appends to `damaged` (fatal) and `odd` (notes).

    Returns a list of records: dicts with keys line, id, seq (original text),
    or an empty list if nothing usable could be read.
    """
    if not raw:
        damaged.append("file is empty")
        return []
    if b"\x00" in raw:
        damaged.append(f"file contains NUL bytes at offset {raw.index(b'\x00')} (binary data?)")
        return []
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError as e:
        damaged.append(f"non-ASCII byte 0x{raw[e.start]:02x} at byte offset {e.start}")
        return []

    if not text.endswith("\n"):
        odd.append("file does not end with a newline (last line may be truncated)")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    records = []
    current = None
    saw_crlf = False
    for lineno, line in enumerate(lines, 1):
        if line.endswith("\r"):
            saw_crlf = True
            line = line[:-1]
        if line.strip() == "":
            odd.append(f"line {lineno}: blank line ignored")
            continue
        if line != line.strip():
            odd.append(f"line {lineno}: leading or trailing whitespace stripped")
            line = line.strip()

        if line.startswith(">"):
            header = line[1:]
            words = header.split()
            if not words:
                damaged.append(f"line {lineno}: header has no identifier")
                current = None
                continue
            current = {"line": lineno, "id": words[0], "parts": []}
            records.append(current)
            continue

        if current is None:
            damaged.append(f"line {lineno}: sequence data before any '>' header")
            continue

        bad = sorted({c for c in line.upper() if c not in IUPAC})
        if bad:
            shown = " ".join(repr(c) for c in bad)
            damaged.append(f"line {lineno}: invalid character(s) {shown} in sequence")
            current["bad"] = True
            continue
        upper = line.upper()
        if line != upper:
            odd.append(f"line {lineno}: lowercase bases (treated as uppercase)")
        if set(upper) - UNAMBIGUOUS:
            odd.append(f"line {lineno}: ambiguity code(s) present "
                       f"{''.join(sorted(set(upper) - UNAMBIGUOUS))}")
        current["parts"].append(line)

    if saw_crlf:
        odd.append("file uses Windows (CRLF) line endings")

    if not records and not damaged:
        damaged.append("no FASTA records found")

    for rec in records:
        if rec.get("bad"):
            continue  # already reported against its bad line
        if not rec["parts"]:
            damaged.append(f"record '{rec['id']}' (line {rec['line']}) has no sequence")
        else:
            rec["seq"] = "".join(rec.pop("parts"))

    ids = {}
    for rec in records:
        ids.setdefault(rec["id"], []).append(rec["line"])
    for ident, where in ids.items():
        if len(where) > 1:
            odd.append(f"identifier '{ident}' used {len(where)} times (lines {', '.join(map(str, where))})")

    return records


def deduplicate(records):
    """Group records by sequence, allowing reverse complement.

    Returns a list of groups in order of first appearance. Each group is a dict
    with keys: rec (first record), same (copies on the same strand as the
    first record, including the first), opposite (copies on the other strand).
    """
    groups = {}
    for rec in records:
        seq = rec["seq"].upper()
        key = min(seq, revcomp(seq))
        group = groups.get(key)
        if group is None:
            group = {"rec": rec, "ref": seq, "same": 0, "opposite": 0}
            groups[key] = group
        if seq == group["ref"]:
            group["same"] += 1
        else:
            group["opposite"] += 1
    return list(groups.values())


def _cap(items):
    shown = items[:MAX_LISTED]
    more = len(items) - len(shown)
    if more:
        shown.append(f"... and {more} more")
    return shown


def main(argv):
    if len(argv) != 2:
        print("usage: ./run FILE.fasta", file=sys.stderr)
        return EXIT_USAGE
    path = argv[1]
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as e:
        print(f"error: cannot read {path}: {e.strerror}", file=sys.stderr)
        return EXIT_USAGE

    damaged, odd = [], []
    records = parse(raw, damaged, odd)
    if damaged:
        print(f"STOPPED: {path} is damaged; no output written.", file=sys.stderr)
        for msg in _cap(damaged):
            print(f"  problem: {msg}", file=sys.stderr)
        return EXIT_DAMAGED

    groups = deduplicate(records)
    out = []
    for g in groups:
        total = g["same"] + g["opposite"]
        out.append(f">{g['rec']['id']} size={total}\n{g['rec']['seq']}\n")
    sys.stdout.write("".join(out))

    removed = len(records) - len(groups)
    print(f"{len(records)} records, {len(groups)} unique, {removed} duplicates removed.", file=sys.stderr)
    for g in groups:
        total = g["same"] + g["opposite"]
        if total > 1:
            print(f"  {g['rec']['id']}: {total} copies "
                  f"({g['same']} same strand, {g['opposite']} opposite strand)", file=sys.stderr)
    for msg in _cap(odd):
        print(f"note: {msg}", file=sys.stderr)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main(sys.argv))
