"""Count FASTQ reads per sample, using the barcode at the start of each read.

Usage: ./run BARCODES.tsv READS.fastq MAX_MISMATCHES

BARCODES.tsv has one sample per line: sample name, tab, barcode.
A read is assigned to the sample whose barcode matches its first bases with
the fewest mismatches, provided that number is at most MAX_MISMATCHES.
"""

import gzip
import sys

from Bio import SeqIO

USAGE = "usage: ./run BARCODES.tsv READS.fastq MAX_MISMATCHES"
RESERVED = ("ambiguous", "unassigned")


def read_barcodes(path):
    """Return a list of (sample, barcode) pairs, in file order."""
    samples = []
    seen_names = set()
    with open(path) as handle:
        for lineno, line in enumerate(handle, 1):
            line = line.rstrip("\r\n")
            if not line.strip():
                continue
            fields = line.split("\t")
            if len(fields) != 2:
                raise ValueError(
                    f"{path}:{lineno}: expected 2 tab-separated columns "
                    "(sample, barcode)"
                )
            name = fields[0].strip()
            barcode = fields[1].strip().upper()
            if not name or not barcode:
                raise ValueError(f"{path}:{lineno}: empty sample name or barcode")
            if not set(barcode) <= set("ACGTN"):
                raise ValueError(
                    f"{path}:{lineno}: barcode {barcode!r} has characters other "
                    "than A, C, G, T, N"
                )
            if name in RESERVED or name in seen_names:
                raise ValueError(f"{path}:{lineno}: sample name {name!r} is reserved or repeated")
            seen_names.add(name)
            samples.append((name, barcode))
    if not samples:
        raise ValueError(f"{path}: no barcodes found")
    return samples


def classify(seq, samples, max_mismatches):
    """Return (sample_or_category, bases) for one read sequence.

    bases is the read length with the barcode removed for an assigned read,
    and the whole read length otherwise.
    """
    best = None
    winners = []  # (sample, barcode length) tied at the best mismatch count
    for name, barcode in samples:
        length = len(barcode)
        if len(seq) < length:
            continue  # read too short to contain this barcode
        mismatches = sum(1 for a, b in zip(seq, barcode) if a != b)
        if best is None or mismatches < best:
            best = mismatches
            winners = [(name, length)]
        elif mismatches == best:
            winners.append((name, length))

    if best is None or best > max_mismatches:
        return "unassigned", len(seq)
    if len(winners) > 1:
        return "ambiguous", len(seq)
    name, length = winners[0]
    return name, len(seq) - length


def open_reads(path):
    if path.endswith(".gz"):
        return gzip.open(path, "rt")
    return open(path)


def count_reads(reads_path, samples, max_mismatches):
    """Return {category: [read_count, base_count]} for all categories."""
    totals = {name: [0, 0] for name, _ in samples}
    totals["ambiguous"] = [0, 0]
    totals["unassigned"] = [0, 0]
    with open_reads(reads_path) as handle:
        for record in SeqIO.parse(handle, "fastq"):
            seq = str(record.seq).upper()
            key, bases = classify(seq, samples, max_mismatches)
            totals[key][0] += 1
            totals[key][1] += bases
    return totals


def main(argv):
    if len(argv) != 3:
        print(USAGE, file=sys.stderr)
        return 2
    barcodes_path, reads_path, mismatch_text = argv

    try:
        max_mismatches = int(mismatch_text)
        if max_mismatches < 0:
            raise ValueError
    except ValueError:
        print(f"MAX_MISMATCHES must be a whole number 0 or more, not {mismatch_text!r}", file=sys.stderr)
        return 2

    try:
        samples = read_barcodes(barcodes_path)
        totals = count_reads(reads_path, samples, max_mismatches)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    print("sample\treads\tbases")
    for name in [name for name, _ in samples] + list(RESERVED):
        reads, bases = totals[name]
        print(f"{name}\t{reads}\t{bases}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
