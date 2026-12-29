"""Count FASTQ reads per sample, using a barcode at the start of each read.

Usage:
    ./run BARCODES.tsv READS.fastq[.gz] MAX_MISMATCHES

BARCODES.tsv: one sample per line, "name<TAB>barcode".
Output (stdout): a TSV table with columns sample, reads, bases.
Notes about unusual but valid input go to stderr.
Damaged input stops the program with exit status 1 and no table.
"""

import argparse
import gzip
import re
import sys
from collections import Counter

AMBIGUOUS = "ambiguous"
UNASSIGNED = "unassigned"

_BARCODE_RE = re.compile(r"[ACGT]+")
_SEQ_RE = re.compile(r"[A-Za-z]*")


class FormatError(Exception):
    """Raised when an input file is malformed or damaged."""


def parse_barcodes(path):
    """Return a list of (name, barcode) pairs, in file order."""
    samples = []
    seen_names = set()
    try:
        fh = open(path, encoding="utf-8")
    except OSError as exc:
        raise FormatError(f"cannot open barcode file {path!r}: {exc.strerror}")
    with fh:
        for lineno, raw in enumerate(fh, start=1):
            line = raw.rstrip("\r\n")
            if line.strip() == "":
                continue  # blank lines are ignored
            fields = line.split("\t")
            if len(fields) != 2:
                raise FormatError(
                    f"barcode file line {lineno}: expected 'name<TAB>barcode', got {line!r}"
                )
            name, barcode = fields[0].strip(), fields[1].strip().upper()
            if not name:
                raise FormatError(f"barcode file line {lineno}: empty sample name")
            if name in seen_names:
                raise FormatError(f"barcode file line {lineno}: duplicate sample name {name!r}")
            if not _BARCODE_RE.fullmatch(barcode):
                raise FormatError(
                    f"barcode file line {lineno}: barcode {barcode!r} must be non-empty and "
                    "contain only A, C, G, T"
                )
            seen_names.add(name)
            samples.append((name, barcode))
    if not samples:
        raise FormatError("barcode file contains no samples")
    return samples


def read_records(path, notes):
    """Yield (read_id, sequence_uppercased) for each FASTQ record.

    Raises FormatError on any damage. Unusual but valid features are
    recorded in `notes` (a Counter) and do not stop the run.
    """
    if path.endswith(".gz"):
        opener = lambda: gzip.open(path, "rt", encoding="utf-8", errors="strict")
    else:
        opener = lambda: open(path, encoding="utf-8", errors="strict")
    try:
        fh = opener()
    except OSError as exc:
        raise FormatError(f"cannot open reads file {path!r}: {exc.strerror}")

    with fh:
        lines = iter(enumerate(fh, start=1))
        pending = None  # one line of look-ahead, used to skip blank lines

        def next_line():
            nonlocal pending
            if pending is not None:
                item, pending = pending, None
                return item
            return next(lines, None)

        def strip(item):
            lineno, raw = item
            if raw.endswith("\r\n") or raw.endswith("\r"):
                notes["CRLF line endings (\\r removed)"] += 1
            return lineno, raw.rstrip("\r\n")

        any_record = False
        while True:
            item = next_line()
            # Blank lines are allowed only between records.
            while item is not None and item[1].strip() == "":
                notes["blank line between records (skipped)"] += 1
                item = next_line()
            if item is None:
                break
            header_no, header = strip(item)
            if not header.startswith("@"):
                raise FormatError(
                    f"reads file line {header_no}: expected a header starting with '@', "
                    f"got {header[:40]!r}; file is damaged"
                )
            seq_item = next_line()
            plus_item = next_line()
            qual_item = next_line()
            if seq_item is None or plus_item is None or qual_item is None:
                raise FormatError(
                    f"reads file: record starting at line {header_no} ({header[:40]!r}) is "
                    "truncated at end of file; file is damaged"
                )
            seq_no, seq = strip(seq_item)
            plus_no, plus = strip(plus_item)
            qual_no, qual = strip(qual_item)
            if not plus.startswith("+"):
                raise FormatError(
                    f"reads file line {plus_no}: expected a '+' separator line; file is damaged"
                )
            if not _SEQ_RE.fullmatch(seq):
                raise FormatError(
                    f"reads file line {seq_no}: sequence contains non-letter characters; "
                    "file is damaged"
                )
            if len(qual) != len(seq):
                raise FormatError(
                    f"reads file line {qual_no}: quality length {len(qual)} does not match "
                    f"sequence length {len(seq)} for read {header[1:]!r}; file is damaged"
                )
            read_id = header[1:].split()[0] if header[1:].strip() else ""
            if not read_id:
                notes["reads with an empty name (counted normally)"] += 1
            if seq != seq.upper():
                notes["reads with lowercase bases (treated as uppercase)"] += 1
            if seq.upper().strip("ACGT") != "":
                notes["reads with N or other non-ACGT letters (counted as mismatches)"] += 1
            if len(seq) == 0:
                notes["empty reads (zero bases)"] += 1
            any_record = True
            yield read_id, seq.upper()

        if not any_record:
            notes["reads file contains no records"] += 1


def classify(seq, samples, max_mismatches):
    """Return the sample index for a read, AMBIGUOUS, or UNASSIGNED.

    A read matches a sample when the first len(barcode) bases differ from the
    barcode at no more than max_mismatches positions. The best (fewest
    mismatches) match wins. If two or more samples tie for the best match,
    the read is ambiguous.
    """
    best = None
    best_idx = []
    for idx, (_name, barcode) in enumerate(samples):
        length = len(barcode)
        if len(seq) < length:
            continue
        dist = sum(1 for a, b in zip(seq, barcode) if a != b)  # seq[:length] vs barcode
        if dist > max_mismatches:
            continue
        if best is None or dist < best:
            best = dist
            best_idx = [idx]
        elif dist == best:
            best_idx.append(idx)
    if not best_idx:
        return UNASSIGNED
    if len(best_idx) > 1:
        return AMBIGUOUS
    return best_idx[0]


def count_reads(barcodes_path, reads_path, max_mismatches):
    """Return (rows, notes). rows is a list of (label, reads, bases)."""
    samples = parse_barcodes(barcodes_path)
    notes = Counter()

    seqs_by_barcode = Counter(bc for _n, bc in samples)
    for bc, n in seqs_by_barcode.items():
        if n > 1:
            names = [name for name, b in samples if b == bc]
            notes[f"barcode {bc} is shared by samples {', '.join(names)} (their reads are ambiguous)"] += 1

    counts = [[0, 0] for _ in samples]
    amb = [0, 0]
    unas = [0, 0]
    short_reads = 0
    for _read_id, seq in read_records(reads_path, notes):
        target = classify(seq, samples, max_mismatches)
        if target == UNASSIGNED:
            unas[0] += 1
            unas[1] += len(seq)
            if any(len(seq) < len(bc) for _n, bc in samples):
                short_reads += 1
        elif target == AMBIGUOUS:
            amb[0] += 1
            amb[1] += len(seq)
        else:
            _name, bc = samples[target]
            counts[target][0] += 1
            counts[target][1] += len(seq) - len(bc)

    if short_reads:
        notes["unassigned reads shorter than some barcode (could not be compared to it)"] += short_reads

    rows = [(name, counts[i][0], counts[i][1]) for i, (name, _bc) in enumerate(samples)]
    rows.append((AMBIGUOUS, amb[0], amb[1]))
    rows.append((UNASSIGNED, unas[0], unas[1]))
    return rows, notes


def format_table(rows):
    lines = ["sample\treads\tbases"]
    for label, reads, bases in rows:
        lines.append(f"{label}\t{reads}\t{bases}")
    return "\n".join(lines) + "\n"


def _non_negative_int(text):
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"must be a whole number, got {text!r}")
    if value < 0:
        raise argparse.ArgumentTypeError(f"must be 0 or more, got {value}")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Count FASTQ reads per sample using barcodes at the start of each read."
    )
    parser.add_argument("barcodes", help="TSV file: sample name, TAB, barcode")
    parser.add_argument("reads", help="FASTQ file (may be gzipped, .gz)")
    parser.add_argument("max_mismatches", type=_non_negative_int,
                        help="maximum mismatches allowed in the barcode")
    args = parser.parse_args(argv)

    try:
        rows, notes = count_reads(args.barcodes, args.reads, args.max_mismatches)
    except FormatError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    sys.stdout.write(format_table(rows))
    for note, count in notes.items():
        if count:
            print(f"note: {count} x {note}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
