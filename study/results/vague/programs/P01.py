"""Trim low-quality 3' ends off FASTQ reads and print a summary.

Usage: ./run READS.fastq MIN_QUALITY MIN_LENGTH

Each read is cut back from its 3' end until its last base has Phred quality
>= MIN_QUALITY. Reads shorter than MIN_LENGTH after trimming are dropped.
The summary goes to stdout; the kept, trimmed reads are written to
READS.trimmed.fastq next to the input file.
"""

import sys
from pathlib import Path

from Bio import SeqIO


def trim_end(record, min_quality):
    """Return the record cut after its last base with quality >= min_quality."""
    quals = record.letter_annotations["phred_quality"]
    end = 0
    for i, q in enumerate(quals, start=1):
        if q >= min_quality:
            end = i
    return record[:end]


def summarise(path, min_quality, min_length):
    out_path = path.with_name(path.stem + ".trimmed.fastq")
    reads_in = bases_in = reads_kept = bases_kept = 0
    qual_sum = gc = acgt = 0

    with open(out_path, "w") as out:
        for record in SeqIO.parse(path, "fastq"):
            reads_in += 1
            bases_in += len(record)

            trimmed = trim_end(record, min_quality)
            if len(trimmed) == 0 or len(trimmed) < min_length:
                continue

            reads_kept += 1
            bases_kept += len(trimmed)
            qual_sum += sum(trimmed.letter_annotations["phred_quality"])
            seq = str(trimmed.seq).upper()
            gc += seq.count("G") + seq.count("C")
            acgt += sum(seq.count(b) for b in "ACGT")
            SeqIO.write(trimmed, out, "fastq")

    mean_quality = f"{qual_sum / bases_kept:.2f}" if bases_kept else "NA"
    gc_percent = f"{100 * gc / acgt:.2f}" if acgt else "NA"
    return [
        ("reads_in", reads_in),
        ("reads_kept", reads_kept),
        ("bases_in", bases_in),
        ("bases_kept", bases_kept),
        ("mean_quality", mean_quality),
        ("gc_percent", gc_percent),
    ]


def main(argv):
    if len(argv) != 3:
        print("usage: ./run READS.fastq MIN_QUALITY MIN_LENGTH", file=sys.stderr)
        return 2
    path = Path(argv[0])
    try:
        min_quality = int(argv[1])
        min_length = int(argv[2])
    except ValueError:
        print("MIN_QUALITY and MIN_LENGTH must be whole numbers", file=sys.stderr)
        return 2
    if not path.is_file():
        print(f"no such file: {path}", file=sys.stderr)
        return 1
    try:
        rows = summarise(path, min_quality, min_length)
    except ValueError as err:
        print(f"could not read {path} as FASTQ: {err}", file=sys.stderr)
        return 1
    for key, value in rows:
        print(f"{key}\t{value}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
