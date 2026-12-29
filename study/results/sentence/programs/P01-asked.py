"""Trim, filter and summarise FASTQ sequencing reads.

Usage:  ./run READS.fastq MIN_QUALITY MIN_LENGTH

* Qualities are Phred+33 (ASCII 33 '!' = Q0 ... 126 '~' = Q93).
* Bases are trimmed from the 3' end while their quality is below MIN_QUALITY.
* Trimmed reads shorter than MIN_LENGTH (and never empty) are discarded.
* The summary goes to stdout; anything odd goes to stderr as warnings.
* A damaged file stops the program with exit status 1 and no summary.

See ASSUMPTIONS.md for the decisions behind these rules.
"""

import gzip
import sys
from collections import Counter
from itertools import islice

PHRED_OFFSET = 33
MAX_PHRED = 93  # '~' is the highest Phred+33 character

EXIT_OK = 0
EXIT_DAMAGED = 1
EXIT_USAGE = 2

USAGE = "usage: ./run READS.fastq MIN_QUALITY MIN_LENGTH"


class DamagedFile(Exception):
    """The input is not well-formed FASTQ; processing must stop."""


class Odd:
    """Collects non-fatal oddities, with the first line number seen for each kind."""

    def __init__(self):
        self.counts = Counter()
        self.first_line = {}

    def note(self, kind, lineno=None):
        self.counts[kind] += 1
        if kind not in self.first_line and lineno is not None:
            self.first_line[kind] = lineno

    def report(self, stream):
        for kind, n in self.counts.items():
            where = f" (first at line {self.first_line[kind]})" if kind in self.first_line else ""
            print(f"warning: {kind}: {n}{where}", file=stream)


def open_bytes(path):
    if path.endswith(".gz"):
        return gzip.open(path, "rb")
    return open(path, "rb")


def iter_records(path, odd):
    """Yield (name, seq, qual) as bytes/str from a FASTQ file, raising DamagedFile on bad structure."""
    with open_bytes(path) as fh:
        numbered = enumerate(fh, start=1)
        saw_crlf = False
        while True:
            group = list(islice(numbered, 4))
            if not group:
                break
            lineno = group[0][0]
            lines = [raw.rstrip(b"\n") for _, raw in group]
            for i, line in enumerate(lines):
                if line.endswith(b"\r"):
                    saw_crlf = True
                    lines[i] = line[:-1]

            if all(line == b"" for line in lines):
                odd.note("blank lines ignored", lineno)
                continue
            if len(group) < 4:
                raise DamagedFile(f"line {lineno}: file ends in the middle of a record (truncated?)")

            header, seq, plus, qual = lines
            if not header.startswith(b"@"):
                raise DamagedFile(f"line {lineno}: expected a header line starting with '@'")
            if not plus.startswith(b"+"):
                raise DamagedFile(f"line {lineno + 2}: expected a '+' separator line")
            if len(qual) != len(seq):
                raise DamagedFile(
                    f"line {lineno + 3}: quality length {len(qual)} does not match "
                    f"sequence length {len(seq)} (record starting line {lineno})"
                )
            for ch in seq:
                if not (65 <= ch <= 90 or 97 <= ch <= 122):
                    raise DamagedFile(
                        f"line {lineno + 1}: invalid character {chr(ch)!r} in sequence"
                    )
            for ch in qual:
                if not (PHRED_OFFSET <= ch <= PHRED_OFFSET + MAX_PHRED):
                    raise DamagedFile(
                        f"line {lineno + 3}: invalid quality character {chr(ch)!r} (not Phred+33)"
                    )

            name = header[1:].split()
            name = name[0].decode("latin-1") if name else ""
            if not name:
                odd.note("reads with an empty name", lineno)
            plus_rest = plus[1:]
            if plus_rest and plus_rest != header[1:]:
                odd.note("'+' line differs from header", lineno + 2)

            if not seq:
                odd.note("empty reads", lineno)
            if any(97 <= ch <= 122 for ch in seq):
                odd.note("reads in lower case", lineno + 1)
            upper = seq.upper()
            if b"N" in upper:
                odd.note("reads containing N", lineno + 1)
            if any(ch not in b"ACGTN" for ch in upper):
                odd.note("reads containing non-ACGTN (ambiguous) bases", lineno + 1)

            yield lineno, name, upper, qual

        if saw_crlf:
            odd.note("Windows (CRLF) line endings")


def trimmed_length(qual, min_quality):
    """Length after removing low-quality bases from the 3' end."""
    end = len(qual)
    while end > 0 and qual[end - 1] - PHRED_OFFSET < min_quality:
        end -= 1
    return end


def summarise(path, min_quality, min_length, odd):
    reads_in = bases_in = reads_kept = bases_kept = 0
    qual_sum = gc = acgt = 0
    min_seen = None
    names = set()

    for lineno, name, seq, qual in iter_records(path, odd):
        reads_in += 1
        bases_in += len(seq)
        if qual:
            lowest = min(qual) - PHRED_OFFSET
            min_seen = lowest if min_seen is None else min(min_seen, lowest)
        if name:
            if name in names:
                odd.note("duplicate read names", lineno)
            names.add(name)

        end = trimmed_length(qual, min_quality)
        if end == 0 or end < min_length:
            continue

        kept_seq = seq[:end]
        kept_qual = qual[:end]
        reads_kept += 1
        bases_kept += end
        qual_sum += sum(kept_qual) - PHRED_OFFSET * end
        gc += kept_seq.count(b"G") + kept_seq.count(b"C")
        acgt += sum(kept_seq.count(b) for b in (b"A", b"C", b"G", b"T"))

    if reads_in and min_seen is not None and min_seen >= 31:
        odd.note(
            f"all quality values are >= Q{min_seen}; check the file is Phred+33 and not Phred+64"
        )
    if reads_in == 0:
        odd.note("file contains no reads")

    return {
        "reads_in": reads_in,
        "reads_kept": reads_kept,
        "bases_in": bases_in,
        "bases_kept": bases_kept,
        "mean_quality": f"{qual_sum / bases_kept:.2f}" if bases_kept else "NA",
        "gc_percent": f"{100 * gc / acgt:.2f}" if acgt else "NA",
    }


def parse_args(argv):
    if len(argv) != 3:
        raise ValueError(USAGE)
    path = argv[0]
    try:
        min_quality = int(argv[1])
        min_length = int(argv[2])
    except ValueError:
        raise ValueError("MIN_QUALITY and MIN_LENGTH must be whole numbers\n" + USAGE)
    if not 0 <= min_quality <= MAX_PHRED:
        raise ValueError(f"MIN_QUALITY must be between 0 and {MAX_PHRED}")
    if min_length < 0:
        raise ValueError("MIN_LENGTH must be 0 or more")
    return path, min_quality, min_length


def main(argv):
    try:
        path, min_quality, min_length = parse_args(argv)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE

    odd = Odd()
    try:
        result = summarise(path, min_quality, min_length, odd)
    except DamagedFile as exc:
        print(f"error: {path} is damaged: {exc}", file=sys.stderr)
        return EXIT_DAMAGED
    except OSError as exc:
        print(f"error: cannot read {path}: {exc.strerror or exc}", file=sys.stderr)
        return EXIT_DAMAGED

    odd.report(sys.stderr)
    for key in ("reads_in", "reads_kept", "bases_in", "bases_kept", "mean_quality", "gc_percent"):
        print(f"{key}\t{result[key]}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
