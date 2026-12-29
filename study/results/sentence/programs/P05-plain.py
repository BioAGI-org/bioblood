#!/usr/bin/env python3
"""Compare a reference coding sequence with a sample of the same gene, codon by codon.

Usage:  ./run reference.fasta sample.fasta

Prints a tab-separated table (to stdout) with one row per codon that differs:
    codon  reference  sample  change  effect

 - codon:     1-based codon number (codon 1 starts at base 1)
 - change:    reference amino acid + codon number + sample amino acid, e.g. R3H.
              '*' denotes a stop codon.
 - effect:    synonymous, missense, nonsense (sample gains a stop),
              stop-lost (reference stop is removed), or unknown (ambiguous base).
Errors are written to stderr and the exit status is 2.
"""
import argparse
import sys

from Bio import SeqIO
from Bio.Seq import Seq

BASES = set("ACGT")
STOP = "*"
HEADER = "codon\treference\tsample\tchange\teffect"


def read_sequence(path):
    """Return the sequence of the first FASTA record in `path`, upper-cased."""
    records = list(SeqIO.parse(path, "fasta"))
    if not records:
        raise ValueError(f"no FASTA record found in {path}")
    if len(records) > 1:
        print(
            f"warning: {path} has {len(records)} records; using the first ({records[0].id})",
            file=sys.stderr,
        )
    seq = str(records[0].seq).upper()
    if not seq:
        raise ValueError(f"empty sequence in {path}")
    return seq


def translate_codon(codon):
    """Translate one codon with the standard genetic code ('*' for stop)."""
    return str(Seq(codon).translate())


def classify(ref_codon, sample_codon, ref_aa, sample_aa):
    """Return the effect label for a changed codon."""
    if not (set(ref_codon) <= BASES and set(sample_codon) <= BASES):
        return "unknown"
    if ref_aa == sample_aa:
        return "synonymous"
    if sample_aa == STOP:
        return "nonsense"
    if ref_aa == STOP:
        return "stop-lost"
    return "missense"


def compare(ref, sample):
    """Return a list of result rows for every codon that differs.

    Each row is (codon_number, ref_codon, sample_codon, change, effect).
    Raises ValueError if the sequences have different lengths.
    """
    if len(ref) != len(sample):
        raise ValueError(
            f"sequences differ in length (reference {len(ref)} bp, sample {len(sample)} bp); "
            "this tool only handles substitutions of the same length"
        )
    leftover = len(ref) % 3
    if leftover:
        print(
            f"warning: sequence length {len(ref)} is not a multiple of 3; "
            f"the last {leftover} base(s) are ignored",
            file=sys.stderr,
        )

    rows = []
    for index in range(len(ref) // 3):
        ref_codon = ref[3 * index: 3 * index + 3]
        sample_codon = sample[3 * index: 3 * index + 3]
        if ref_codon == sample_codon:
            continue
        ref_aa = translate_codon(ref_codon)
        sample_aa = translate_codon(sample_codon)
        number = index + 1
        change = f"{ref_aa}{number}{sample_aa}"
        effect = classify(ref_codon, sample_codon, ref_aa, sample_aa)
        rows.append((number, ref_codon, sample_codon, change, effect))
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="List the codons that differ between a reference and a sample gene, "
        "and what each change does to the protein."
    )
    parser.add_argument("reference", help="FASTA file with the reference gene")
    parser.add_argument("sample", help="FASTA file with the sample (patient) gene")
    args = parser.parse_args(argv)

    try:
        ref = read_sequence(args.reference)
        sample = read_sequence(args.sample)
        rows = compare(ref, sample)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    lines = [HEADER]
    lines += ["\t".join(str(field) for field in row) for row in rows]
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
