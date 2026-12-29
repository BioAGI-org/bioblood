#!/usr/bin/env python3
"""Count FASTQ reads per sample, assigning each read by its barcode prefix.

Usage: ./run BARCODES.tsv READS.fastq MAX_MISMATCHES

stdout: TSV table with columns sample, reads, bases.
stderr: warnings about odd input, and the reason if the input is damaged.
Exit status: 0 on success, 2 on bad usage or damaged/invalid input.
"""
import argparse
import itertools
import re
import sys
from collections import Counter

AMBIGUOUS = "ambiguous"
UNASSIGNED = "unassigned"

BARCODE_RE = re.compile(r"[ACGT]+")
READ_SEQ_RE = re.compile(r"[ACGTNacgtn]*")
QUAL_RE = re.compile(r"[!-~]*")  # Phred+33 printable range, ASCII 33..126


class InputError(Exception):
    """The input is damaged or invalid, so processing stops."""


class Odd:
    """Collects warnings about unusual but not fatal input.

    The first LIMIT warnings of each kind are printed; a total is printed at the end.
    """

    LIMIT = 5

    def __init__(self):
        self.counts = Counter()

    def note(self, kind, message):
        self.counts[kind] += 1
        if self.counts[kind] <= self.LIMIT:
            print(f"warning: {message}", file=sys.stderr)

    def summary(self):
        for kind, n in self.counts.items():
            if n > self.LIMIT:
                print(f"warning: {kind}: {n} occurrences in total", file=sys.stderr)


def hamming(a, b):
    """Number of differing positions between two equal-length strings."""
    return sum(1 for x, y in zip(a, b) if x != y)


def open_text(path, what):
    try:
        return open(path, encoding="utf-8", newline="")
    except OSError as e:
        raise InputError(f"cannot open {what} file {path!r}: {e.strerror}")


def read_barcodes(path, odd):
    """Return a list of (sample name, barcode) in file order."""
    try:
        with open_text(path, "barcodes") as fh:
            lines = fh.read().splitlines()
    except UnicodeDecodeError:
        raise InputError("barcodes file is not UTF-8 text")

    barcodes = []
    names = set()
    for lineno, line in enumerate(lines, 1):
        if not line.strip():
            odd.note("blank barcode line", f"barcodes file line {lineno} is blank; ignored")
            continue
        fields = line.split("\t")
        if len(fields) != 2:
            raise InputError(
                f"barcodes file line {lineno}: expected 2 tab-separated fields "
                f"(sample, barcode), found {len(fields)}"
            )
        name, seq = fields[0].strip(), fields[1].strip().upper()
        if not name:
            raise InputError(f"barcodes file line {lineno}: empty sample name")
        if name in (AMBIGUOUS, UNASSIGNED):
            raise InputError(f"barcodes file line {lineno}: {name!r} is a reserved name")
        if name in names:
            raise InputError(f"barcodes file line {lineno}: duplicate sample name {name!r}")
        if not BARCODE_RE.fullmatch(seq):
            raise InputError(
                f"barcodes file line {lineno}: barcode {seq!r} must be non-empty and "
                f"contain only A, C, G, T"
            )
        names.add(name)
        barcodes.append((name, seq))

    if not barcodes:
        raise InputError("barcodes file contains no barcodes")
    return barcodes


def check_barcodes(barcodes, max_mm, odd):
    """Warn about barcode-set properties that affect how reads are assigned."""
    lengths = {len(seq) for _, seq in barcodes}
    if len(lengths) > 1:
        odd.note("barcode lengths differ",
                 f"barcodes have different lengths {sorted(lengths)}; each is compared "
                 f"with the read's first bases of its own length")
    shortest = min(lengths)
    if max_mm >= shortest:
        odd.note("MAX_MISMATCHES large",
                 f"MAX_MISMATCHES ({max_mm}) is at least the shortest barcode length "
                 f"({shortest}); most reads will match several samples")
    for i in range(len(barcodes)):
        for j in range(i + 1, len(barcodes)):
            (ni, si), (nj, sj) = barcodes[i], barcodes[j]
            m = min(len(si), len(sj))
            d = hamming(si[:m], sj[:m])
            if d <= 2 * max_mm:
                odd.note(
                    "barcodes too similar",
                    f"barcodes {ni!r} and {nj!r} differ at {d} position(s) over their first "
                    f"{m} bases; reads within {max_mm} mismatch(es) of both are counted as ambiguous",
                )


def iter_fastq(fh, odd):
    """Yield (read name, sequence) for each record. Raise InputError if damaged."""
    numbered = enumerate(fh, 1)
    while True:
        group = list(itertools.islice(numbered, 4))
        if not group:
            return
        start = group[0][0]
        if len(group) < 4:
            if all(not raw.strip() for _, raw in group):
                odd.note("blank lines at end", f"blank line(s) at the end of the reads file (from line {start}); ignored")
                return
            raise InputError(
                f"reads file is truncated: the record starting at line {start} has "
                f"{len(group)} of 4 lines"
            )
        if start == 1 and group[0][1].endswith("\r\n"):
            odd.note("CRLF line endings", "reads file has Windows (CRLF) line endings")
        texts = [raw.rstrip("\r\n") for _, raw in group]
        header, seq, plus, qual = texts

        if not header.startswith("@"):
            raise InputError(f"reads file line {start}: expected a line starting with '@', found {header[:30]!r}")
        if not plus.startswith("+"):
            raise InputError(f"reads file line {start + 2}: expected a line starting with '+'")
        if plus[1:] and plus[1:] != header[1:]:
            odd.note("'+' line differs from header",
                     f"reads file line {start + 2}: '+' line repeats a name different from the header")
        if not READ_SEQ_RE.fullmatch(seq):
            bad = sorted(set(seq) - set("ACGTNacgtn"))
            raise InputError(f"reads file line {start + 1}: invalid sequence character(s) {''.join(bad)!r}")
        if len(seq) != len(qual):
            raise InputError(
                f"reads file line {start + 3}: quality length {len(qual)} differs from "
                f"sequence length {len(seq)} (record starting at line {start})"
            )
        if not QUAL_RE.fullmatch(qual):
            raise InputError(f"reads file line {start + 3}: quality line has characters outside the printable range")
        if seq != seq.upper():
            odd.note("lowercase bases", f"reads file line {start + 1}: lowercase bases found (treated as uppercase)")

        yield header[1:].split(maxsplit=1)[0] if header[1:].strip() else "", seq.upper()


def classify(seq, barcodes, max_mm):
    """Return the sample name, AMBIGUOUS, or UNASSIGNED for a read sequence.

    A read goes to the barcode with the fewest mismatches, provided that is at most max_mm.
    If two or more barcodes tie for the fewest, the read is AMBIGUOUS.
    """
    best = None
    best_names = []
    for name, bc in barcodes:
        L = len(bc)
        if len(seq) < L:
            continue
        d = hamming(seq[:L], bc)
        if d > max_mm:
            continue
        if best is None or d < best:
            best = d
            best_names = [name]
        elif d == best:
            best_names.append(name)
    if not best_names:
        return UNASSIGNED
    if len(best_names) > 1:
        return AMBIGUOUS
    return best_names[0]


def count(barcodes_path, reads_path, max_mm, odd):
    barcodes = read_barcodes(barcodes_path, odd)
    check_barcodes(barcodes, max_mm, odd)
    longest = max(len(seq) for _, seq in barcodes)
    barcode_len = {name: len(seq) for name, seq in barcodes}

    totals = {name: [0, 0] for name, _ in barcodes}
    totals[AMBIGUOUS] = [0, 0]
    totals[UNASSIGNED] = [0, 0]

    n_reads = 0
    seen_names = set()
    try:
        with open_text(reads_path, "reads") as fh:
            for read_name, seq in iter_fastq(fh, odd):
                n_reads += 1
                if not read_name:
                    odd.note("empty read name", "a read has an empty name")
                elif hash(read_name) in seen_names:
                    odd.note("possible duplicate read name", f"read name {read_name!r} appears more than once")
                else:
                    seen_names.add(hash(read_name))
                if len(seq) < longest:
                    odd.note("read shorter than barcode",
                             f"read {read_name!r} has {len(seq)} bases, shorter than the longest barcode ({longest})")
                if "N" in seq[:longest]:
                    odd.note("N in barcode region", f"read {read_name!r} has N in its barcode region")

                sample = classify(seq, barcodes, max_mm)
                if sample in (AMBIGUOUS, UNASSIGNED):
                    totals[sample][0] += 1
                    totals[sample][1] += len(seq)
                else:
                    totals[sample][0] += 1
                    totals[sample][1] += len(seq) - barcode_len[sample]
    except UnicodeDecodeError:
        raise InputError("reads file is not UTF-8 text")

    if n_reads == 0:
        odd.note("no reads", "the reads file contains no reads")
    elif totals[UNASSIGNED][0] * 2 > n_reads:
        odd.note("many unassigned", f"more than half of the reads ({totals[UNASSIGNED][0]} of {n_reads}) are unassigned")

    return [(name, *totals[name]) for name, _ in barcodes] + [
        (AMBIGUOUS, *totals[AMBIGUOUS]),
        (UNASSIGNED, *totals[UNASSIGNED]),
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Count reads per sample by barcode prefix.")
    parser.add_argument("barcodes", help="TSV file: sample name, TAB, barcode")
    parser.add_argument("reads", help="FASTQ file of reads")
    parser.add_argument("max_mismatches", type=int, help="maximum mismatches allowed in the barcode")
    args = parser.parse_args(argv)
    if args.max_mismatches < 0:
        parser.error("MAX_MISMATCHES must be 0 or more")

    odd = Odd()
    try:
        rows = count(args.barcodes, args.reads, args.max_mismatches, odd)
    except InputError as e:
        print(f"error: {e}", file=sys.stderr)
        print("error: stopped; no counts were written", file=sys.stderr)
        return 2

    sys.stdout.write("sample\treads\tbases\n")
    for name, reads, bases in rows:
        sys.stdout.write(f"{name}\t{reads}\t{bases}\n")
    odd.summary()
    return 0


if __name__ == "__main__":
    sys.exit(main())
