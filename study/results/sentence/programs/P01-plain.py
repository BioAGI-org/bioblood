"""Trim low-quality bases from the 3' end of FASTQ reads and print a summary.

Usage: ./run READS.fastq MIN_QUALITY MIN_LENGTH

Output is tab-separated "name<TAB>value" lines on stdout.
See ASSUMPTIONS.md for the decisions made where the request was open.
"""

import argparse
import sys

from Bio import SeqIO


def non_negative_int(text):
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not an integer: {text!r}")
    if value < 0:
        raise argparse.ArgumentTypeError(f"must be 0 or more: {text!r}")
    return value


def trim_3prime(record, min_quality):
    """Remove bases from the 3' end while their Phred quality is below min_quality.

    Trimming stops at the first base (from the end) that meets the threshold.
    Low-quality bases further inside the read are left alone.
    """
    quals = record.letter_annotations["phred_quality"]
    end = len(quals)
    while end > 0 and quals[end - 1] < min_quality:
        end -= 1
    return record[:end]


def summarise(path, min_quality, min_length):
    reads_in = 0
    bases_in = 0
    reads_kept = 0
    bases_kept = 0
    quality_sum = 0
    gc_count = 0

    with open(path) as handle:
        for record in SeqIO.parse(handle, "fastq"):
            reads_in += 1
            bases_in += len(record)

            trimmed = trim_3prime(record, min_quality)
            if len(trimmed) < min_length:
                continue

            reads_kept += 1
            bases_kept += len(trimmed)
            quality_sum += sum(trimmed.letter_annotations["phred_quality"])
            seq = str(trimmed.seq).upper()
            gc_count += seq.count("G") + seq.count("C")

    if bases_kept:
        mean_quality = f"{quality_sum / bases_kept:.2f}"
        gc_percent = f"{100.0 * gc_count / bases_kept:.2f}"
    else:
        # No bases survived, so there is nothing to average.
        mean_quality = "NA"
        gc_percent = "NA"

    return [
        ("reads_in", reads_in),
        ("reads_kept", reads_kept),
        ("bases_in", bases_in),
        ("bases_kept", bases_kept),
        ("mean_quality", mean_quality),
        ("gc_percent", gc_percent),
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Trim low-quality bases from FASTQ reads and summarise the result."
    )
    parser.add_argument("reads", help="input FASTQ file (Phred+33 qualities)")
    parser.add_argument(
        "min_quality", type=non_negative_int,
        help="trim 3' bases with Phred quality below this value",
    )
    parser.add_argument(
        "min_length", type=non_negative_int,
        help="discard reads shorter than this after trimming",
    )
    args = parser.parse_args(argv)

    try:
        rows = summarise(args.reads, args.min_quality, args.min_length)
    except OSError as exc:
        print(f"error: cannot read {args.reads}: {exc.strerror}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"error: malformed FASTQ in {args.reads}: {exc}", file=sys.stderr)
        return 1

    for name, value in rows:
        print(f"{name}\t{value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
