"""Find open reading frames (ATG to stop) on both strands of a genome FASTA file."""

import argparse
import sys

from Bio import SeqIO
from Bio.Seq import Seq

START_CODON = "ATG"
STOP_CODONS = {"TAA", "TAG", "TGA"}


def find_orfs(seq, min_len):
    """Find ORFs on one strand.

    seq is an uppercase DNA string read 5' to 3'. Returns a list of
    (start, end, protein) where start is 0-based, end is exclusive and
    includes the stop codon, and protein has no stop symbol.
    Only the most upstream ATG in each frame before a stop is used.
    ORFs with no stop codon are dropped.
    """
    orfs = []
    for frame in range(3):
        start = None
        for i in range(frame, len(seq) - 2, 3):
            codon = seq[i : i + 3]
            if start is None:
                if codon == START_CODON:
                    start = i
            elif codon in STOP_CODONS:
                protein = str(Seq(seq[start:i]).translate())
                if len(protein) >= min_len:
                    orfs.append((start, i + 3, protein))
                start = None
    orfs.sort()
    return orfs


def orf_rows(genome_seq, min_len):
    """Yield (strand, start, end, protein) in 1-based forward-genome coordinates."""
    seq = genome_seq.upper()
    n = len(seq)
    for start, end, protein in find_orfs(seq, min_len):
        yield "+", start + 1, end, protein
    rc = str(Seq(seq).reverse_complement())
    for start, end, protein in find_orfs(rc, min_len):
        yield "-", n - end + 1, n - start, protein


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="List open reading frames (ATG to stop) on both strands of a genome FASTA file."
    )
    parser.add_argument("fasta", help="genome FASTA file")
    parser.add_argument(
        "min_length", type=int, help="skip proteins shorter than this many amino acids"
    )
    args = parser.parse_args(argv)
    if args.min_length < 1:
        parser.error("MIN_LENGTH must be at least 1")

    try:
        records = list(SeqIO.parse(args.fasta, "fasta"))
    except (OSError, ValueError) as err:
        print(f"error: cannot read {args.fasta}: {err}", file=sys.stderr)
        return 1

    out = sys.stdout
    out.write("\t".join(["id", "strand", "start", "end", "length", "protein"]) + "\n")
    for record in records:
        for strand, start, end, protein in orf_rows(str(record.seq), args.min_length):
            fields = [record.id, strand, start, end, len(protein), protein]
            out.write("\t".join(str(f) for f in fields) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
