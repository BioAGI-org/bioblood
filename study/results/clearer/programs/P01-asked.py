#!/usr/bin/env python3
"""Trim, filter and summarise a FASTQ file of sequencing reads.

Usage:  ./run READS.fastq MIN_QUALITY MIN_LENGTH

* Bases are trimmed from the 3' end while their Phred quality (Phred+33) is
  below MIN_QUALITY.
* Reads shorter than MIN_LENGTH after trimming are discarded.
* Cleaned reads are written to <name>.trimmed.fastq next to the input.
* A tab-separated summary is printed to stdout.
* Warnings about anything unusual go to stderr.
* If the file is damaged, nothing is summarised: an error goes to stderr and
  the program exits with status 2 (and no output file is left behind).

Only the standard library is used.
"""
import gzip
import os
import sys
from collections import Counter

EXIT_USAGE = 1
EXIT_DAMAGED = 2
PHRED_OFFSET = 33
HIGHEST_EXPECTED_Q = 41  # 'J' in Phred+33 (Illumina 1.8+); above this is unusual


class DamagedFile(Exception):
    """The input is not valid FASTQ."""


class UsageError(Exception):
    """Bad command-line arguments."""


# ---------------------------------------------------------------- arguments

def parse_args(argv):
    if len(argv) != 3:
        raise UsageError("usage: ./run READS.fastq MIN_QUALITY MIN_LENGTH")
    path = argv[0]
    try:
        min_quality = int(argv[1])
        min_length = int(argv[2])
    except ValueError:
        raise UsageError("MIN_QUALITY and MIN_LENGTH must be whole numbers")
    if min_quality < 0:
        raise UsageError("MIN_QUALITY must be 0 or more")
    if min_length < 0:
        raise UsageError("MIN_LENGTH must be 0 or more")
    if not os.path.isfile(path):
        raise UsageError(f"no such file: {path}")
    return path, min_quality, min_length


def output_path_for(path):
    base = path[:-3] if path.endswith(".gz") else path
    root, _ext = os.path.splitext(base)
    return root + ".trimmed.fastq"


# ------------------------------------------------------------------ parsing

def iter_lines(path):
    """Yield (line_number, line_bytes) with the line ending removed."""
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rb") as fh:
        for lineno, raw in enumerate(fh, 1):
            yield lineno, raw.rstrip(b"\r\n")


def iter_records(path, warnings):
    """Yield (header, seq, plus, qual, first_line_no) for every record.

    Raises DamagedFile if the file is not well-formed FASTQ.
    """
    lines = iter_lines(path)
    try:
        while True:
            try:
                lineno, header = next(lines)
            except StopIteration:
                return
            if header == b"":
                # A blank line is only tolerated after the last record.
                for lno, rest in lines:
                    if rest != b"":
                        raise DamagedFile(
                            f"blank line {lineno} is followed by data on line {lno}")
                return
            rec = [(lineno, header)]
            for _ in range(3):
                try:
                    rec.append(next(lines))
                except StopIteration:
                    raise DamagedFile(
                        f"file ends in the middle of the record starting on line {lineno}")
            (l1, hdr), (l2, seq), (l3, plus), (l4, qual) = rec
            _check_record(hdr, seq, plus, qual, l1, l2, l3, l4, warnings)
            yield hdr, seq, plus, qual, l1
    except (OSError, EOFError) as exc:  # truncated or corrupt gzip, etc.
        raise DamagedFile(f"cannot read the file completely: {exc}")


def _check_record(hdr, seq, plus, qual, l1, l2, l3, l4, warnings):
    if not hdr.startswith(b"@"):
        raise DamagedFile(f"line {l1}: expected a header starting with '@'")
    if not plus.startswith(b"+"):
        raise DamagedFile(f"line {l3}: expected a '+' separator line")
    if not seq.isalpha() and seq != b"":
        raise DamagedFile(f"line {l2}: sequence contains non-letter characters")
    if len(seq) != len(qual):
        raise DamagedFile(
            f"line {l4}: quality length ({len(qual)}) differs from sequence "
            f"length ({len(seq)}) for the read starting on line {l1}")
    for ch in qual:
        if ch < PHRED_OFFSET or ch > 126:
            raise DamagedFile(
                f"line {l4}: invalid quality character {chr(ch)!r} "
                f"(expected Phred+33, characters '!' to '~')")
    if not hdr[1:].split():
        warnings["read with an empty name (header is just '@')"] += 1
    if plus[1:] and plus[1:] != hdr[1:]:
        warnings["'+' line text differs from the header"] += 1


# ---------------------------------------------------------------- processing

def process(path, min_quality, min_length, warnings):
    """Trim, filter and summarise. Returns a dict of summary values.

    Writes the cleaned reads to a temporary file and renames it on success.
    Raises DamagedFile; in that case no output file is produced.
    """
    out_path = output_path_for(path)
    tmp_path = out_path + ".partial"
    stats = Counter()
    names = Counter()
    max_q = 0
    try:
        with open(tmp_path, "wb") as out:
            for hdr, seq, plus, qual, _lineno in iter_records(path, warnings):
                stats["reads_in"] += 1
                stats["bases_in"] += len(seq)
                names[hdr[1:].split()[0] if hdr[1:].split() else b""] += 1

                quals = [ch - PHRED_OFFSET for ch in qual]
                if quals:
                    max_q = max(max_q, max(quals))

                # Trim from the 3' end while quality is below the threshold.
                end = len(seq)
                while end > 0 and quals[end - 1] < min_quality:
                    end -= 1

                if end < min_length:
                    stats["reads_discarded_short"] += 1
                    continue

                kept_seq = seq[:end]
                kept_qual = qual[:end]
                stats["reads_kept"] += 1
                stats["bases_kept"] += end
                stats["qual_sum"] += sum(quals[:end])

                upper = kept_seq.upper()
                stats["gc"] += upper.count(b"G") + upper.count(b"C")
                if upper.count(b"N"):
                    stats["reads_with_N"] += 1
                if kept_seq != upper:
                    stats["reads_lowercase"] += 1
                if any(ch not in b"ACGTN" for ch in upper):
                    stats["reads_nonstandard_base"] += 1

                out.write(hdr + b"\n" + kept_seq + b"\n" + b"+\n" + kept_qual + b"\n")
        os.replace(tmp_path, out_path)
    except BaseException:
        _remove_quietly(tmp_path)
        raise

    summary = {
        "reads_in": stats["reads_in"],
        "reads_kept": stats["reads_kept"],
        "bases_in": stats["bases_in"],
        "bases_kept": stats["bases_kept"],
        "mean_quality": (stats["qual_sum"] / stats["bases_kept"]
                         if stats["bases_kept"] else None),
        "gc_percent": (100.0 * stats["gc"] / stats["bases_kept"]
                       if stats["bases_kept"] else None),
        "output": out_path,
    }
    _record_odd_things(summary, stats, names, max_q, warnings)
    return summary


def _remove_quietly(path):
    try:
        os.remove(path)
    except OSError:
        pass


def _record_odd_things(summary, stats, names, max_q, warnings):
    if stats["reads_in"] == 0:
        warnings["the file contains no reads"] += 1
    if stats["reads_discarded_short"]:
        warnings[f"note: {stats['reads_discarded_short']} read(s) discarded as shorter than MIN_LENGTH"] += 1
    dups = sum(c - 1 for c in names.values() if c > 1)
    if dups:
        warnings[f"{dups} duplicate read name(s)"] += 1
    if stats["reads_with_N"]:
        warnings[f"{stats['reads_with_N']} kept read(s) contain N bases"] += 1
    if stats["reads_lowercase"]:
        warnings[f"{stats['reads_lowercase']} kept read(s) contain lowercase bases"] += 1
    if stats["reads_nonstandard_base"]:
        warnings[f"{stats['reads_nonstandard_base']} kept read(s) contain bases other than ACGTN"] += 1
    if max_q > HIGHEST_EXPECTED_Q:
        warnings[f"quality scores up to Q{max_q} seen; above Q{HIGHEST_EXPECTED_Q} is unusual, "
                 f"check the quality encoding"] += 1
    if stats["reads_in"] and stats["reads_kept"] == 0:
        warnings["no reads survived the filter"] += 1
    if summary["mean_quality"] is None and stats["reads_in"]:
        warnings["no bases were kept, so mean quality and GC are not defined (NA)"] += 1


# --------------------------------------------------------------------- main

def format_summary(s):
    def num(v, fmt):
        return "NA" if v is None else format(v, fmt)
    return "\n".join([
        f"reads_in\t{s['reads_in']}",
        f"reads_kept\t{s['reads_kept']}",
        f"bases_in\t{s['bases_in']}",
        f"bases_kept\t{s['bases_kept']}",
        f"mean_quality\t{num(s['mean_quality'], '.2f')}",
        f"gc_percent\t{num(s['gc_percent'], '.2f')}",
    ]) + "\n"


def main(argv):
    try:
        path, min_quality, min_length = parse_args(argv)
    except UsageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE

    warnings = Counter()
    try:
        summary = process(path, min_quality, min_length, warnings)
    except DamagedFile as exc:
        print(f"error: {path} is damaged: {exc}", file=sys.stderr)
        print("no summary written", file=sys.stderr)
        return EXIT_DAMAGED

    sys.stdout.write(format_summary(summary))
    for msg, count in warnings.items():
        if count and msg.startswith("note: "):
            print(msg, file=sys.stderr)
        elif count:
            print(f"warning: {msg}", file=sys.stderr)
    print(f"cleaned reads written to {summary['output']}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
