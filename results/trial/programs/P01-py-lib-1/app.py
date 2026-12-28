"""Trim and summarise sequencing reads (FASTQ).

Usage: ./run reads.fastq MIN_QUALITY MIN_LENGTH

Pure standard library. Every check runs before anything is printed, so a
refused input never leaves output on stdout.
"""
import re
import sys

MAX_QUALITY = 93          # '~' is quality 93 (Phred+33)
QUALITY_OFFSET = 33       # '!' is quality 0
SEQ_LETTERS = set("ACGTNacgtn")


class InputError(Exception):
    """An argument or file that must be refused."""


def parse_whole_number(text, name):
    if not re.fullmatch(r"[0-9]+", text):
        raise InputError(f"{name} must be a whole number, got {text!r}")
    return int(text)


def read_fastq(path):
    """Return a list of (sequence, qualities) tuples. Qualities are integers."""
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        raise InputError(f"cannot read {path!r}: {exc.strerror}")

    try:
        text = data.decode("ascii")
    except UnicodeDecodeError:
        raise InputError("file is not plain ASCII text")

    lines = text.split("\n")
    if text.endswith("\n"):
        lines.pop()                      # the terminator of the last line
    lines = [ln[:-1] if ln.endswith("\r") else ln for ln in lines]
    if lines and lines[-1] == "":
        lines.pop()                      # the file may end in one blank line
    if not lines:
        raise InputError("file has no records")
    if any(ln == "" for ln in lines):
        raise InputError("blank line inside the file")
    if len(lines) % 4 != 0:
        raise InputError("a record is cut short at the end of the file")

    reads = []
    for i in range(0, len(lines), 4):
        number = i // 4 + 1
        header, seq, plus, qual = lines[i:i + 4]
        if not header.startswith("@") or len(header) < 2:
            raise InputError(f"record {number}: header must be @ followed by a name")
        if not plus.startswith("+"):
            raise InputError(f"record {number}: separator line must start with +")
        bad = set(seq) - SEQ_LETTERS
        if bad:
            raise InputError(f"record {number}: invalid sequence character {sorted(bad)[0]!r}")
        if any(not (QUALITY_OFFSET <= ord(c) <= QUALITY_OFFSET + MAX_QUALITY) for c in qual):
            raise InputError(f"record {number}: quality character outside ! to ~")
        if len(qual) != len(seq):
            raise InputError(f"record {number}: {len(seq)} bases but {len(qual)} qualities")
        reads.append((seq, [ord(c) - QUALITY_OFFSET for c in qual]))
    return reads


def ratio_2dp(num, den):
    """num/den to 2 decimals, rounding half up; 'NA' when den is 0."""
    if den == 0:
        return "NA"
    hundredths = (2 * num * 100 + den) // (2 * den)
    return f"{hundredths // 100}.{hundredths % 100:02d}"


def summarise(reads, min_quality, min_length):
    reads_in = len(reads)
    bases_in = 0
    reads_kept = 0
    bases_kept = 0
    quality_sum = 0
    gc = 0
    acgt = 0

    for seq, quals in reads:
        bases_in += len(seq)
        end = len(seq)
        while end > 0 and quals[end - 1] < min_quality:
            end -= 1                     # trim from the end only
        if end < min_length:
            continue
        reads_kept += 1
        bases_kept += end
        quality_sum += sum(quals[:end])
        for base in seq[:end].upper():
            if base in "GC":
                gc += 1
                acgt += 1
            elif base in "AT":
                acgt += 1
            # N is left out of the GC denominator too

    return [
        ("reads_in", str(reads_in)),
        ("reads_kept", str(reads_kept)),
        ("bases_in", str(bases_in)),
        ("bases_kept", str(bases_kept)),
        ("mean_quality", ratio_2dp(quality_sum, bases_kept)),
        ("gc_percent", ratio_2dp(100 * gc, acgt)),
    ]


def run(argv):
    if len(argv) != 3:
        raise InputError("usage: ./run reads.fastq MIN_QUALITY MIN_LENGTH")
    path, quality_text, length_text = argv

    min_quality = parse_whole_number(quality_text, "MIN_QUALITY")
    if min_quality > MAX_QUALITY:
        raise InputError(f"MIN_QUALITY must be from 0 to {MAX_QUALITY}")
    min_length = parse_whole_number(length_text, "MIN_LENGTH")
    if min_length < 1:
        raise InputError("MIN_LENGTH must be 1 or more")

    reads = read_fastq(path)
    rows = summarise(reads, min_quality, min_length)
    return "".join(f"{name}\t{value}\n" for name, value in rows)


def main():
    try:
        output = run(sys.argv[1:])
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:             # safety net: short message, never a trace
        print(f"error: unexpected failure ({type(exc).__name__})", file=sys.stderr)
        return 1
    sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
