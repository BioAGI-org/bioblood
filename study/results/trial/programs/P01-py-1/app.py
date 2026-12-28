"""Trim and summarise FASTQ sequencing reads.

Usage: ./run reads.fastq MIN_QUALITY MIN_LENGTH

On success prints six tab-separated lines to stdout and exits 0.
On any invalid input prints a short message to stderr, nothing to stdout,
and exits 1.
"""
import math
import re
import sys
from fractions import Fraction

NA = "NA"
SEQ_LETTERS = set("ACGTN")
ACGT = set("ACGT")
GC = set("GC")
QUAL_OFFSET = 33          # '!' is quality 0
QUAL_MAX = 93             # '~' is quality 93
USAGE = "usage: ./run reads.fastq MIN_QUALITY MIN_LENGTH"


class Refuse(Exception):
    """Input that must be refused with a message and a non-zero exit."""


def parse_min_quality(text):
    if not re.fullmatch(r"[0-9]+", text):
        raise Refuse(f"MIN_QUALITY must be a whole number from 0 to {QUAL_MAX}, got {text!r}")
    value = int(text)
    if value > QUAL_MAX:
        raise Refuse(f"MIN_QUALITY must be from 0 to {QUAL_MAX}, got {text!r}")
    return value


def parse_min_length(text):
    if not re.fullmatch(r"[0-9]+", text):
        raise Refuse(f"MIN_LENGTH must be a whole number of 1 or more, got {text!r}")
    value = int(text)
    if value < 1:
        raise Refuse(f"MIN_LENGTH must be 1 or more, got {text!r}")
    return value


def read_lines(path):
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        raise Refuse(f"cannot read {path!r}: {exc.strerror or exc}") from None
    # latin-1 maps every byte to one character, so odd bytes are caught by the
    # character checks below instead of raising a decode error.
    lines = data.decode("latin-1").split("\n")
    if lines[-1] == "":            # normal end of file after a line ending
        lines.pop()
    lines = [line[:-1] if line.endswith("\r") else line for line in lines]
    if lines and lines[-1] == "":  # the one blank line a file may end with
        lines.pop()
    return lines


def parse_fastq(lines):
    if not lines:
        raise Refuse("file has no records")
    if any(line == "" for line in lines):
        raise Refuse("blank line inside the file")
    if len(lines) % 4 != 0:
        raise Refuse("file ends with a record that is cut short")

    reads = []
    for number, start in enumerate(range(0, len(lines), 4), start=1):
        head, seq, plus, qual = lines[start:start + 4]
        if not head.startswith("@") or len(head) < 2:
            raise Refuse(f"record {number}: header must be '@' followed by a name")
        if not plus.startswith("+"):
            raise Refuse(f"record {number}: separator line must start with '+'")
        seq = seq.upper()
        bad = set(seq) - SEQ_LETTERS
        if bad:
            raise Refuse(f"record {number}: sequence has characters not allowed: {''.join(sorted(bad))!r}")
        if len(qual) != len(seq):
            raise Refuse(f"record {number}: {len(seq)} bases but {len(qual)} qualities")
        for char in qual:
            if not QUAL_OFFSET <= ord(char) <= QUAL_OFFSET + QUAL_MAX:
                raise Refuse(f"record {number}: quality character {char!r} is not allowed")
        reads.append((seq, [ord(char) - QUAL_OFFSET for char in qual]))
    return reads


def trim_and_filter(reads, min_quality, min_length):
    kept = []
    for seq, quals in reads:
        end = len(seq)
        while end > 0 and quals[end - 1] < min_quality:
            end -= 1
        if end >= min_length:
            kept.append((seq[:end], quals[:end]))
    return kept


def round_half_up(value):
    """Exact rounding of a Fraction to 2 decimals, half up; returns text."""
    hundredths = math.floor(value * 100 + Fraction(1, 2))
    return f"{hundredths // 100}.{hundredths % 100:02d}"


def summarise(reads, kept):
    reads_in = len(reads)
    bases_in = sum(len(seq) for seq, _ in reads)
    reads_kept = len(kept)
    bases_kept = sum(len(seq) for seq, _ in kept)
    quality_sum = sum(sum(quals) for _, quals in kept)
    acgt = sum(1 for seq, _ in kept for base in seq if base in ACGT)
    gc = sum(1 for seq, _ in kept for base in seq if base in GC)

    mean_quality = NA if bases_kept == 0 else round_half_up(Fraction(quality_sum, bases_kept))
    gc_percent = NA if acgt == 0 else round_half_up(Fraction(100 * gc, acgt))
    return [
        ("reads_in", str(reads_in)),
        ("reads_kept", str(reads_kept)),
        ("bases_in", str(bases_in)),
        ("bases_kept", str(bases_kept)),
        ("mean_quality", mean_quality),
        ("gc_percent", gc_percent),
    ]


def main(argv):
    if len(argv) != 3:
        raise Refuse(USAGE)
    path, quality_text, length_text = argv
    min_quality = parse_min_quality(quality_text)
    min_length = parse_min_length(length_text)
    reads = parse_fastq(read_lines(path))
    kept = trim_and_filter(reads, min_quality, min_length)
    rows = summarise(reads, kept)
    # Everything is computed before printing, so a refusal never leaves partial output.
    sys.stdout.write("".join(f"{name}\t{value}\n" for name, value in rows))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Refuse as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:  # never show a traceback as the message
        print(f"error: unexpected failure ({type(exc).__name__})", file=sys.stderr)
        sys.exit(1)
