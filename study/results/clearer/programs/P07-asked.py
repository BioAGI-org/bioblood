#!/usr/bin/env python3
"""Count reads per sample from their barcode, tolerating a few sequencing errors.

Usage:
    ./run BARCODES.tsv READS.fastq MAX_MISMATCHES

BARCODES.tsv : two tab-separated columns per line: sample name, barcode.
READS.fastq  : FASTQ (optionally gzipped, *.gz). Each read starts with a barcode.
MAX_MISMATCHES : a read is assigned to the barcode with the fewest mismatches,
                 provided that number is <= MAX_MISMATCHES.

Output (stdout): TSV with columns sample, reads, bases.
Notes about odd features of the input go to stderr.
Exit status: 0 ok, 1 bad command line or barcode file, 2 damaged reads file
(in which case nothing is written to stdout).

Standard library only (the input is a simple, fully checked format).
"""
import gzip
import re
import sys
import zlib
from collections import Counter

UNASSIGNED = "unassigned"
AMBIGUOUS = "ambiguous"
RESERVED_NAMES = {UNASSIGNED, AMBIGUOUS}

EXIT_OK = 0
EXIT_USAGE = 1
EXIT_DAMAGED = 2

_SEQ_RE = re.compile(r"[A-Za-z]*")
_BARCODE_RE = re.compile(r"[ACGT]+")


class UsageError(Exception):
    """Bad command line or barcode file."""


class DamagedFile(Exception):
    """The reads file is damaged or truncated."""


class Notes:
    """Counts of odd-but-not-fatal features, with the first place each was seen."""

    MESSAGES = {
        "crlf": "lines with Windows (CRLF) line endings",
        "blank_line": "blank lines outside records (skipped)",
        "lowercase": "reads containing lowercase bases (treated as uppercase)",
        "non_acgt": "reads containing letters other than A/C/G/T (e.g. N); these count as mismatches",
        "empty_read": "empty reads (zero-length sequence)",
        "empty_name": "records with no read name",
        "dup_name": "read names that appear more than once (all copies are counted)",
        "short_read": "reads shorter than a barcode (cannot be assigned)",
        "mm_all": "MAX_MISMATCHES is at least a barcode length, so the barcode cannot discriminate",
    }

    def __init__(self):
        self.counts = Counter()
        self.first_seen = {}

    def add(self, key, where):
        self.counts[key] += 1
        self.first_seen.setdefault(key, where)

    def report(self, stream):
        if not self.counts:
            print("Notes: no odd features found.", file=stream)
            return
        print("Notes (odd features; counted but not fatal):", file=stream)
        for key, n in self.counts.most_common():
            print(
                f"  {n:>8} x {self.MESSAGES[key]} (first at {self.first_seen[key]})",
                file=stream,
            )


def read_barcodes(path):
    """Return [(sample, barcode), ...] in file order, validated."""
    try:
        fh = open(path, encoding="utf-8")
    except OSError as exc:
        raise UsageError(f"cannot open barcodes file {path!r}: {exc.strerror}")
    barcodes = []
    with fh:
        for lineno, raw in enumerate(fh, 1):
            line = raw.rstrip("\r\n")
            if not line.strip():
                continue
            fields = line.split("\t")
            where = f"{path}:{lineno}"
            if len(fields) != 2:
                raise UsageError(
                    f"{where}: expected 2 tab-separated columns (sample, barcode), found {len(fields)}"
                )
            sample = fields[0].strip()
            barcode = fields[1].strip().upper()
            if not sample:
                raise UsageError(f"{where}: empty sample name")
            if sample in RESERVED_NAMES:
                raise UsageError(f"{where}: sample name {sample!r} is reserved")
            if not _BARCODE_RE.fullmatch(barcode):
                raise UsageError(f"{where}: barcode {fields[1]!r} must contain only A, C, G, T")
            barcodes.append((sample, barcode))
    if not barcodes:
        raise UsageError(f"{path}: no barcodes found")
    seen_samples = {}
    seen_barcodes = {}
    for sample, barcode in barcodes:
        if sample in seen_samples:
            raise UsageError(f"sample {sample!r} is listed more than once")
        seen_samples[sample] = True
        if barcode in seen_barcodes:
            raise UsageError(
                f"barcode {barcode} is used by both {seen_barcodes[barcode]!r} and {sample!r}"
            )
        seen_barcodes[barcode] = sample
    return barcodes


def hamming(a, b):
    """Number of positions at which two equal-length strings differ."""
    return sum(x != y for x, y in zip(a, b))


def assign(seq, barcodes, max_mismatches):
    """Return the sample name for a read, UNASSIGNED, or AMBIGUOUS.

    The read's prefix is compared with each barcode of the same length.
    The barcode with the fewest mismatches wins if it has at most
    max_mismatches mismatches. A tie for the fewest is AMBIGUOUS.
    """
    best = None
    best_samples = []
    for sample, barcode in barcodes:
        length = len(barcode)
        if len(seq) < length:
            continue
        d = hamming(seq[:length], barcode)
        if d > max_mismatches:
            continue
        if best is None or d < best:
            best = d
            best_samples = [sample]
        elif d == best:
            best_samples.append(sample)
    if best is None:
        return UNASSIGNED
    if len(best_samples) > 1:
        return AMBIGUOUS
    return best_samples[0]


def _numbered_lines(fh, notes):
    for lineno, raw in enumerate(fh, 1):
        if raw.endswith("\r\n"):
            notes.add("crlf", f"line {lineno}")
        yield lineno, raw.rstrip("\r\n")


def iter_fastq(fh, notes):
    """Yield (header_line_number, name, sequence, quality) for each record.

    Raises DamagedFile at the first problem; nothing after it is read.
    """
    lines = _numbered_lines(fh, notes)
    for lineno, header in lines:
        if not header.strip():
            notes.add("blank_line", f"line {lineno}")
            continue
        if not header.startswith("@"):
            raise DamagedFile(
                f"line {lineno}: expected a header line starting with '@', found {header[:40]!r}"
            )
        body = []
        for _ in range(3):
            item = next(lines, None)
            if item is None:
                raise DamagedFile(
                    f"file ends inside the record whose header is at line {lineno} (truncated)"
                )
            body.append(item)
        (seq_no, seq), (plus_no, plus), (qual_no, qual) = body
        if not plus.startswith("+"):
            raise DamagedFile(f"line {plus_no}: expected a '+' separator line, found {plus[:40]!r}")
        if not _SEQ_RE.fullmatch(seq):
            raise DamagedFile(f"line {seq_no}: sequence contains non-letter characters")
        if len(qual) != len(seq):
            raise DamagedFile(
                f"line {qual_no}: quality length {len(qual)} differs from sequence length {len(seq)}"
            )
        if any(not (33 <= ord(c) <= 126) for c in qual):
            raise DamagedFile(f"line {qual_no}: quality string has characters outside ASCII 33-126")

        name = header[1:].split(maxsplit=1)
        if not name:
            notes.add("empty_name", f"line {lineno}")
            name = ""
        else:
            name = name[0]
        yield lineno, name, seq, qual


def count_reads(reads_path, barcodes, max_mismatches, notes):
    """Return (per-sample [reads, bases] dict, barcode-length lookup)."""
    lengths = {sample: len(bc) for sample, bc in barcodes}
    totals = {sample: [0, 0] for sample, _ in barcodes}
    totals[AMBIGUOUS] = [0, 0]
    totals[UNASSIGNED] = [0, 0]
    seen_names = set()

    # newline="" keeps CRLF visible so it can be reported; latin-1 never fails to decode.
    if reads_path.endswith(".gz"):
        opener = lambda: gzip.open(reads_path, "rt", encoding="latin-1", newline="")
    else:
        opener = lambda: open(reads_path, encoding="latin-1", newline="")
    try:
        fh = opener()
    except OSError as exc:
        raise UsageError(f"cannot open reads file {reads_path!r}: {exc.strerror}")

    with fh:
        try:
            for lineno, name, seq, qual in iter_fastq(fh, notes):
                where = f"line {lineno}"
                if name:
                    if name in seen_names:
                        notes.add("dup_name", f"{where} ({name!r})")
                    seen_names.add(name)
                if seq != seq.upper():
                    notes.add("lowercase", where)
                    seq = seq.upper()
                if not seq:
                    notes.add("empty_read", where)
                elif not set(seq) <= set("ACGT"):
                    notes.add("non_acgt", where)

                key = assign(seq, barcodes, max_mismatches)
                if key in (UNASSIGNED, AMBIGUOUS):
                    totals[key][0] += 1
                    totals[key][1] += len(seq)
                else:
                    totals[key][0] += 1
                    totals[key][1] += len(seq) - lengths[key]
                if key == UNASSIGNED and len(seq) < min(lengths.values()):
                    notes.add("short_read", where)
        except (EOFError, zlib.error, OSError, UnicodeDecodeError) as exc:
            raise DamagedFile(f"cannot read the file to the end (compressed data damaged?): {exc}")
    return totals


def check_barcode_lengths(barcodes, max_mismatches, notes):
    for sample, barcode in barcodes:
        if max_mismatches >= len(barcode):
            notes.add("mm_all", f"sample {sample!r}, barcode {barcode} (length {len(barcode)})")


def parse_args(argv):
    if len(argv) != 3:
        raise UsageError("usage: ./run BARCODES.tsv READS.fastq MAX_MISMATCHES")
    barcodes_path, reads_path, mm_text = argv
    try:
        max_mismatches = int(mm_text)
    except ValueError:
        raise UsageError(f"MAX_MISMATCHES must be a whole number, got {mm_text!r}")
    if max_mismatches < 0:
        raise UsageError("MAX_MISMATCHES must be 0 or more")
    return barcodes_path, reads_path, max_mismatches


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        barcodes_path, reads_path, max_mismatches = parse_args(argv)
        barcodes = read_barcodes(barcodes_path)
        notes = Notes()
        check_barcode_lengths(barcodes, max_mismatches, notes)
        totals = count_reads(reads_path, barcodes, max_mismatches, notes)
    except UsageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE
    except DamagedFile as exc:
        print(f"error: reads file is damaged, stopping. {exc}", file=sys.stderr)
        print("No counts were written.", file=sys.stderr)
        return EXIT_DAMAGED

    out_rows = [s for s, _ in barcodes] + [AMBIGUOUS, UNASSIGNED]
    print("sample\treads\tbases")
    for name in out_rows:
        reads, bases = totals[name]
        print(f"{name}\t{reads}\t{bases}")
    notes.report(sys.stderr)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
