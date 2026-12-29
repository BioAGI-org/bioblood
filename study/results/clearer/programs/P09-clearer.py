"""Remove duplicate sequences from a nucleotide FASTA file, counting both strands.

Usage: ./run FILE.fasta

Writes the de-duplicated FASTA to stdout (one line per sequence, header is the
first word of the first copy's header followed by " size=N").
Writes a report to stderr (copy counts, unusual-but-valid data notes).
Exits 1 with no stdout output if the file is damaged; exits 2 for I/O errors.
"""

import sys
from collections import OrderedDict

from Bio.Seq import reverse_complement

# IUPAC nucleotide codes (both cases). '-' and '.' are alignment gaps: unusual, but valid.
NUCLEOTIDE_LETTERS = set("ACGTUNRYSWKMBDHVacgtunryswkmbdhv")
GAP_CHARS = set("-.")


class DamagedFile(Exception):
    """Raised when the input cannot be trusted; carries a line number and message."""

    def __init__(self, line_no, message):
        super().__init__(message)
        self.line_no = line_no
        self.message = message


class Record:
    __slots__ = ("header_id", "seq", "line_no")

    def __init__(self, header_id, line_no):
        self.header_id = header_id
        self.seq = []
        self.line_no = line_no


def parse(text):
    """Parse FASTA text strictly. Returns (records, notes). Raises DamagedFile."""
    records = []
    notes = OrderedDict()  # note text -> count
    current = None

    def note(key):
        notes[key] = notes.get(key, 0) + 1

    lines = text.split("\n")
    # A trailing newline produces one empty final element; that is normal, not a blank line.
    if lines[-1] == "":
        lines.pop()
    else:
        note("file does not end with a newline")

    for line_no, raw in enumerate(lines, start=1):
        line = raw
        if line.endswith("\r"):
            line = line[:-1]
            note("Windows (CRLF) line endings")
        if line != line.strip():
            note("leading or trailing whitespace on a line (removed)")
        stripped = line.strip()

        if stripped == "":
            note("blank line(s) ignored")
            continue

        if stripped.startswith(";"):
            note("obsolete ';' comment line(s) ignored")
            continue

        if stripped.startswith(">"):
            if current is not None and not current.seq:
                raise DamagedFile(
                    current.line_no,
                    f"record '{current.header_id}' (header at line {current.line_no}) has no sequence",
                )
            header = stripped[1:]
            words = header.split()
            if not words:
                note("header with no identifier (output uses 'size=N' only)")
                header_id = ""
            else:
                # Description text after the first word is dropped, as in the example output.
                header_id = words[0]
            current = Record(header_id, line_no)
            records.append(current)
            continue

        # Sequence line
        if current is None:
            raise DamagedFile(line_no, "sequence data before the first '>' header")
        bad = sorted({c for c in stripped if c not in NUCLEOTIDE_LETTERS and c not in GAP_CHARS})
        if bad:
            shown = " ".join(repr(c) for c in bad)
            raise DamagedFile(
                line_no,
                f"invalid character(s) in sequence: {shown} (expected IUPAC nucleotide codes)",
            )
        if any(c in GAP_CHARS for c in stripped):
            note("alignment gap characters ('-' or '.') in sequence")
        if any(c.islower() for c in stripped):
            note("lowercase bases (soft-masked sequence; compared case-insensitively)")
        current.seq.append(stripped)

    if current is not None and not current.seq:
        raise DamagedFile(
            current.line_no,
            f"record '{current.header_id}' (header at line {current.line_no}) has no sequence; file looks truncated",
        )
    if not records:
        raise DamagedFile(0, "no FASTA records found (empty file or no '>' headers)")

    return records, notes


def group(records):
    """Group records whose sequence matches another on either strand.

    Returns an OrderedDict: canonical key -> list of (record, strand) in input order,
    where strand is '+' for the same orientation as the first copy and '-' for the reverse complement.
    """
    groups = OrderedDict()
    for rec in records:
        seq = "".join(rec.seq).upper()
        rc = reverse_complement(seq).upper()
        key = min(seq, rc)
        groups.setdefault(key, []).append((rec, seq, rc))

    result = OrderedDict()
    for key, members in groups.items():
        first_seq = members[0][1]
        entries = []
        for rec, seq, rc in members:
            strand = "+" if seq == first_seq else "-"
            entries.append((rec, strand))
        result[key] = entries
    return result


def run(path, out, err):
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        print(f"ERROR: cannot read {path}: {exc.strerror}", file=err)
        return 2

    try:
        text = data.decode("ascii")
    except UnicodeDecodeError as exc:
        print(f"ERROR: {path} is damaged: non-ASCII byte at offset {exc.start}", file=err)
        return 1

    try:
        records, notes = parse(text)
    except DamagedFile as exc:
        where = f"line {exc.line_no}: " if exc.line_no else ""
        print(f"ERROR: {path} is damaged: {where}{exc.message}. Nothing written.", file=err)
        return 1

    groups = group(records)

    lines_out = []
    report = []
    n_removed = 0
    for key, entries in groups.items():
        first_rec = entries[0][0]
        count = len(entries)
        n_removed += count - 1
        header_id = first_rec.header_id
        header = f"{header_id} size={count}" if header_id else f"size={count}"
        lines_out.append(f">{header}")
        lines_out.append("".join(first_rec.seq))
        if count > 1:
            same = sum(1 for _, s in entries if s == "+")
            opp = count - same
            name = header_id or f"(no id, line {first_rec.line_no})"
            report.append(f"  {name}: {count} copies ({same} same strand, {opp} opposite strand)")

    out.write("\n".join(lines_out) + "\n")

    print(
        f"Read {len(records)} records; {len(groups)} unique sequences kept; "
        f"{n_removed} duplicate(s) removed.",
        file=err,
    )
    if report:
        print("Copies per kept sequence (only those with duplicates):", file=err)
        for line in report:
            print(line, file=err)
    else:
        print("No duplicates found.", file=err)
    if notes:
        print("Unusual but valid data (not treated as damage):", file=err)
        for text_note, n in notes.items():
            print(f"  {text_note}: {n}", file=err)
    return 0


def main(argv):
    if len(argv) != 2:
        print("usage: ./run FILE.fasta", file=sys.stderr)
        return 2
    return run(argv[1], sys.stdout, sys.stderr)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
