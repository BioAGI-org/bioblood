"""Collapse duplicate FASTA sequences, treating reverse complements as duplicates.

Usage: ./run FILE.fasta   (or ./run - to read from stdin)

Output goes to stdout. Each distinct sequence is written once, in the order
of its first appearance, with the ID of that first record and a
`size=N` tag giving the number of copies (both strands counted together).
"""

import argparse
import sys

from Bio import SeqIO
from Bio.Seq import Seq

# Characters that are treated as nucleotides (IUPAC DNA codes plus gap).
DNA_LETTERS = set("ACGTNRYSWKMBDHV-")


def canonical_key(seq):
    """Return a key shared by a sequence and its reverse complement.

    Non-DNA sequences (e.g. protein) are only compared on the forward strand.
    """
    upper = seq.upper()
    if not set(upper) <= DNA_LETTERS:
        return upper
    reverse = str(Seq(upper).reverse_complement())
    return min(upper, reverse)


def collapse(records):
    """Yield (first_record, copy_count) for each distinct sequence, in input order."""
    groups = {}  # key -> [first_record, count]; dicts keep insertion order
    for record in records:
        key = canonical_key(str(record.seq))
        if key in groups:
            groups[key][1] += 1
        else:
            groups[key] = [record, 1]
    for first_record, count in groups.values():
        yield first_record, count


def write_fasta(out, entries):
    for record, count in entries:
        out.write(f">{record.id} size={count}\n")
        out.write(str(record.seq) + "\n")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Remove duplicate FASTA sequences (including reverse "
        "complements), printing each once with its copy count."
    )
    parser.add_argument("fasta", help="input FASTA file, or - for stdin")
    args = parser.parse_args(argv)

    try:
        if args.fasta == "-":
            records = list(SeqIO.parse(sys.stdin, "fasta"))
        else:
            with open(args.fasta, "r") as handle:
                records = list(SeqIO.parse(handle, "fasta"))
    except OSError as exc:
        print(f"error: cannot read {args.fasta}: {exc.strerror}", file=sys.stderr)
        return 1

    write_fasta(sys.stdout, collapse(records))
    return 0


if __name__ == "__main__":
    sys.exit(main())
