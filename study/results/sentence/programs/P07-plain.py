"""Count reads per sample by the barcode at the start of each read.

Usage:
    ./run BARCODES.tsv READS.fastq MAX_MISMATCHES

See ASSUMPTIONS.md for the rules used where the request was not specific.
"""

import argparse
import gzip
import sys

from Bio import SeqIO

AMBIGUOUS = "ambiguous"
UNASSIGNED = "unassigned"


def read_barcodes(path):
    """Return a list of (sample_name, barcode) from a two-column TSV.

    Blank lines and lines starting with '#' are skipped. Barcodes are
    upper-cased. Duplicate sample names are an error.
    """
    barcodes = []
    names = set()
    with open(path) as handle:
        for line_no, line in enumerate(handle, start=1):
            line = line.rstrip("\r\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            fields = line.split("\t")
            if len(fields) < 2:
                raise ValueError(
                    f"{path}:{line_no}: expected 'sample<TAB>barcode', got {line!r}"
                )
            name, barcode = fields[0].strip(), fields[1].strip().upper()
            if not name or not barcode:
                raise ValueError(f"{path}:{line_no}: empty sample name or barcode")
            if name in names:
                raise ValueError(f"{path}:{line_no}: duplicate sample name {name!r}")
            names.add(name)
            barcodes.append((name, barcode))
    if not barcodes:
        raise ValueError(f"{path}: no barcodes found")
    return barcodes


def mismatches(read_seq, barcode):
    """Hamming distance between the barcode and the start of the read.

    A barcode base beyond the end of a short read counts as a mismatch.
    """
    count = 0
    for i, base in enumerate(barcode):
        if i >= len(read_seq) or read_seq[i] != base:
            count += 1
    return count


def classify(read_seq, barcodes, max_mismatches):
    """Return (label, barcode_length_or_None).

    label is a sample name, AMBIGUOUS (several barcodes tie for the best
    match) or UNASSIGNED (no barcode within max_mismatches).
    """
    best = None
    best_names = []
    for name, barcode in barcodes:
        d = mismatches(read_seq, barcode)
        if best is None or d < best:
            best = d
            best_names = [(name, barcode)]
        elif d == best:
            best_names.append((name, barcode))
    if best > max_mismatches:
        return UNASSIGNED, None
    if len(best_names) > 1:
        return AMBIGUOUS, None
    name, barcode = best_names[0]
    return name, len(barcode)


def open_reads(path):
    if path.endswith(".gz"):
        return gzip.open(path, "rt")
    return open(path)


def count_reads(barcodes, reads_path, max_mismatches):
    """Return a dict label -> [reads, bases] for every sample and the two
    special labels. Every sample is present even if it has no reads."""
    totals = {name: [0, 0] for name, _ in barcodes}
    totals[AMBIGUOUS] = [0, 0]
    totals[UNASSIGNED] = [0, 0]

    with open_reads(reads_path) as handle:
        for record in SeqIO.parse(handle, "fastq"):
            read_seq = str(record.seq).upper()
            label, bc_len = classify(read_seq, barcodes, max_mismatches)
            if bc_len is None:
                bases = len(read_seq)
            else:
                bases = max(0, len(read_seq) - bc_len)
            totals[label][0] += 1
            totals[label][1] += bases
    return totals


def format_table(barcodes, totals):
    lines = ["sample\treads\tbases"]
    for name, _ in barcodes:
        reads, bases = totals[name]
        lines.append(f"{name}\t{reads}\t{bases}")
    for label in (AMBIGUOUS, UNASSIGNED):
        reads, bases = totals[label]
        lines.append(f"{label}\t{reads}\t{bases}")
    return "\n".join(lines) + "\n"


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Count reads per sample from the barcode at the start of each read."
    )
    parser.add_argument("barcodes", help="TSV of sample<TAB>barcode")
    parser.add_argument("reads", help="FASTQ file (may be gzipped)")
    parser.add_argument(
        "max_mismatches",
        type=int,
        help="largest number of mismatched barcode bases still counted as a match",
    )
    args = parser.parse_args(argv)
    if args.max_mismatches < 0:
        parser.error("MAX_MISMATCHES must be 0 or more")
    return args


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        barcodes = read_barcodes(args.barcodes)
        totals = count_reads(barcodes, args.reads, args.max_mismatches)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    sys.stdout.write(format_table(barcodes, totals))
    return 0


if __name__ == "__main__":
    sys.exit(main())
