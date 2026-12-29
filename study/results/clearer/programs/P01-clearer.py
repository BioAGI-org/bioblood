"""Trim, filter and summarise FASTQ sequencing reads.

Usage: ./run READS.fastq MIN_QUALITY MIN_LENGTH

- Bases are trimmed from the 3' end while their Phred quality (Phred+33)
  is below MIN_QUALITY.
- Reads shorter than MIN_LENGTH after trimming are discarded.
- Kept reads are written to <input>.trimmed.fastq next to the input.
- The summary is printed to stdout; notes and diagnostics go to stderr.
- A damaged file stops the program with exit status 1 and no summary.
"""

import gzip
import os
import re
import sys

PHRED_OFFSET = 33
USAGE = "usage: ./run READS.fastq MIN_QUALITY MIN_LENGTH"

SEQ_RE = re.compile(r"[A-Za-z]*")
QUAL_RE = re.compile(r"[!-~]*")  # ASCII 33..126
STANDARD_BASES = set("ACGTN")


class Damaged(Exception):
    """The input is not valid FASTQ."""


class Notes:
    """Counts of unusual-but-valid features, reported on stderr."""

    def __init__(self):
        self.counts = {}
        self.labels = {}

    def add(self, key, label):
        self.counts[key] = self.counts.get(key, 0) + 1
        self.labels[key] = label

    def report(self):
        for key, count in self.counts.items():
            print(f"note: {self.labels[key]} ({count})", file=sys.stderr)


def open_binary(path):
    if path.endswith(".gz"):
        return gzip.open(path, "rb")
    return open(path, "rb")


def iter_lines(path, notes):
    """Yield (line_number, text) with the line terminator removed."""
    try:
        with open_binary(path) as fh:
            for lineno, raw in enumerate(fh, 1):
                if raw.endswith(b"\n"):
                    raw = raw[:-1]
                if raw.endswith(b"\r"):
                    raw = raw[:-1]
                    notes.add("crlf", "file uses CRLF line endings (written back as LF)")
                try:
                    text = raw.decode("ascii")
                except UnicodeDecodeError:
                    raise Damaged(f"line {lineno} contains non-ASCII bytes")
                yield lineno, text
    except (EOFError, OSError) as exc:
        # gzip.BadGzipFile is an OSError; a truncated gzip raises EOFError.
        # A missing file is handled before we get here.
        raise Damaged(f"cannot read the file completely ({exc})")
    except Exception as exc:  # zlib.error and similar corrupt-stream errors
        if isinstance(exc, Damaged):
            raise
        raise Damaged(f"cannot decompress the file ({exc})")


def next_line(lines, header_lineno, what):
    item = next(lines, None)
    if item is None:
        raise Damaged(
            f"file ends inside the record starting at line {header_lineno} "
            f"(missing {what}); the file looks truncated"
        )
    return item


def iter_records(path, notes):
    """Yield (name, seq, qual) for each record; raise Damaged on bad structure."""
    lines = iter_lines(path, notes)
    while True:
        item = next(lines, None)
        if item is None:
            return
        lineno, header = item
        if header == "":
            # Blank lines are only acceptable as trailing padding.
            rest = list(lines)
            if any(text.strip() for _, text in rest):
                raise Damaged(f"blank line {lineno} is followed by more data")
            notes.add("trailing", "trailing blank lines at end of file ignored")
            return
        if not header.startswith("@"):
            raise Damaged(f"line {lineno} should start with '@' but starts with {header[:20]!r}")
        if header == "@":
            notes.add("noname", "reads with an empty name")

        _, seq = next_line(lines, lineno, "sequence line")
        plus_no, plus = next_line(lines, lineno, "'+' line")
        _, qual = next_line(lines, lineno, "quality line")

        if not plus.startswith("+"):
            raise Damaged(f"line {plus_no} should start with '+'")
        if not SEQ_RE.fullmatch(seq):
            raise Damaged(f"record at line {lineno} has non-letter characters in its sequence")
        if not QUAL_RE.fullmatch(qual):
            raise Damaged(f"record at line {lineno} has invalid quality characters")
        if len(seq) != len(qual):
            raise Damaged(
                f"record at line {lineno}: sequence has {len(seq)} bases "
                f"but quality has {len(qual)} characters"
            )

        if len(seq) == 0:
            notes.add("empty", "zero-length reads")
        if seq != seq.upper():
            notes.add("lower", "reads containing lowercase bases (kept as they are)")
        if any(b not in STANDARD_BASES for b in seq.upper()):
            notes.add("iupac", "reads containing ambiguity codes other than N")

        yield header[1:], seq, qual


def output_path(path):
    base = path[:-3] if path.endswith(".gz") else path
    for ext in (".fastq", ".fq"):
        if base.endswith(ext):
            base = base[: -len(ext)]
            break
    return base + ".trimmed.fastq"


class UsageError(Exception):
    pass


def parse_nonneg(text, label):
    try:
        value = int(text)
    except ValueError:
        raise UsageError(f"{label} must be a whole number, got {text!r}")
    if value < 0:
        raise UsageError(f"{label} must not be negative, got {value}")
    return value


def fmt(value):
    return "NA" if value is None else f"{value:.2f}"


def main(argv):
    if len(argv) != 3:
        print(USAGE, file=sys.stderr)
        return 2
    path = argv[0]
    try:
        min_quality = parse_nonneg(argv[1], "MIN_QUALITY")
        min_length = parse_nonneg(argv[2], "MIN_LENGTH")
    except UsageError as exc:
        print(f"error: {exc}\n{USAGE}", file=sys.stderr)
        return 2

    if not os.path.isfile(path):
        print(f"error: no such file: {path}", file=sys.stderr)
        return 1

    out_path = output_path(path)
    tmp_path = out_path + ".tmp"
    notes = Notes()

    reads_in = bases_in = reads_kept = bases_kept = 0
    reads_trimmed = reads_short = 0
    qual_sum = gc = acgt = 0

    try:
        with open(tmp_path, "w", encoding="ascii", newline="\n") as out:
            for name, seq, qual in iter_records(path, notes):
                reads_in += 1
                bases_in += len(seq)

                end = len(qual)
                while end > 0 and ord(qual[end - 1]) - PHRED_OFFSET < min_quality:
                    end -= 1
                if end < len(qual):
                    reads_trimmed += 1
                if end < min_length:
                    reads_short += 1
                    continue

                kept_seq = seq[:end]
                kept_qual = qual[:end]
                reads_kept += 1
                bases_kept += end
                qual_sum += sum(ord(c) - PHRED_OFFSET for c in kept_qual)
                upper = kept_seq.upper()
                gc += upper.count("G") + upper.count("C")
                acgt += upper.count("A") + upper.count("C") + upper.count("G") + upper.count("T")
                out.write(f"@{name}\n{kept_seq}\n+\n{kept_qual}\n")
        os.replace(tmp_path, out_path)
    except Damaged as exc:
        _remove_quietly(tmp_path)
        print(f"error: input file is damaged: {exc}. Stopping; no summary written.", file=sys.stderr)
        return 1
    except OSError as exc:
        _remove_quietly(tmp_path)
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if reads_in == 0:
        notes.add("nodata", "file contains no reads")

    mean_quality = qual_sum / bases_kept if bases_kept else None
    gc_percent = 100.0 * gc / acgt if acgt else None

    print(f"reads_in\t{reads_in}")
    print(f"reads_kept\t{reads_kept}")
    print(f"bases_in\t{bases_in}")
    print(f"bases_kept\t{bases_kept}")
    print(f"mean_quality\t{fmt(mean_quality)}")
    print(f"gc_percent\t{fmt(gc_percent)}")

    print(
        f"info: {reads_trimmed} read(s) trimmed, {reads_short} discarded as shorter than "
        f"{min_length}; kept reads written to {out_path}",
        file=sys.stderr,
    )
    notes.report()
    return 0


def _remove_quietly(path):
    try:
        os.remove(path)
    except OSError:
        pass


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
