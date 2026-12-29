"""Compare a reference gene with a patient gene, codon by codon.

Usage: ./run reference.fasta sample.fasta

Prints one tab-separated row per codon that differs:
codon number, reference codon, sample codon, amino-acid change, effect.
See ASSUMPTIONS.md for the choices the request left open.
"""

import sys

from Bio import SeqIO
from Bio.Data.CodonTable import unambiguous_dna_by_id

TABLE = unambiguous_dna_by_id[1]  # standard genetic code
HEADER = "codon\treference\tsample\tchange\teffect"
BASES = set("ACGT")


def die(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def read_one_sequence(path):
    try:
        records = list(SeqIO.parse(path, "fasta"))
    except (OSError, ValueError) as exc:
        die(f"cannot read {path}: {exc}")
    if len(records) != 1:
        die(f"{path} must contain exactly one FASTA record, found {len(records)}")
    return str(records[0].seq).upper().replace("U", "T")


def amino_acid(codon):
    """One-letter amino acid, '*' for stop, 'X' if the codon has a non-ACGT base."""
    if not set(codon) <= BASES:
        return "X"
    if codon in TABLE.stop_codons:
        return "*"
    return TABLE.forward_table[codon]


def effect_of(ref_aa, sample_aa):
    if ref_aa == "X" or sample_aa == "X":
        return "undetermined (non-ACGT base)"
    if ref_aa == sample_aa:
        return "synonymous"
    if sample_aa == "*":
        return "nonsense"
    if ref_aa == "*":
        return "stop lost"
    return "missense"


def main(argv):
    if len(argv) != 2:
        die("usage: ./run reference.fasta sample.fasta")
    ref = read_one_sequence(argv[0])
    sample = read_one_sequence(argv[1])

    if len(ref) != len(sample):
        die(f"sequences differ in length ({len(ref)} vs {len(sample)}); "
            "only equal-length genes can be compared")
    if len(ref) % 3:
        print(f"warning: length {len(ref)} is not a multiple of 3; "
              f"last {len(ref) % 3} base(s) ignored", file=sys.stderr)

    print(HEADER)
    for i in range(len(ref) // 3):
        ref_codon = ref[3 * i:3 * i + 3]
        sample_codon = sample[3 * i:3 * i + 3]
        if ref_codon == sample_codon:
            continue
        ref_aa = amino_acid(ref_codon)
        sample_aa = amino_acid(sample_codon)
        effect = effect_of(ref_aa, sample_aa)
        change = f"{ref_aa}{i + 1}{sample_aa}"
        print(f"{i + 1}\t{ref_codon}\t{sample_codon}\t{change}\t{effect}")


if __name__ == "__main__":
    main(sys.argv[1:])
