"""Codon usage and synonymous-codon share for the genes in a FASTA file.

Usage: ./run genes.fasta TABLE   (TABLE: NCBI genetic code 1, 2 or 11)
"""
import argparse
import sys
from collections import Counter

from Bio import SeqIO
from Bio.Data import CodonTable

TABLES = (1, 2, 11)
BASES = frozenset("ACGT")


def codon_to_amino(table_id):
    """Map each of the 64 codons to its amino acid letter, with '*' for stop."""
    table = CodonTable.unambiguous_dna_by_id[table_id]
    mapping = dict(table.forward_table)
    for stop in table.stop_codons:
        mapping[stop] = "*"
    return mapping


def count_codons(path):
    """Count in-frame codons (read from the first base) across all records.

    Codons containing anything other than A, C, G or T are skipped.
    A trailing partial codon (length not a multiple of 3) is ignored.
    """
    counts = Counter()
    records = 0
    skipped = 0
    for record in SeqIO.parse(path, "fasta"):
        records += 1
        seq = str(record.seq).upper()
        for i in range(0, len(seq) - len(seq) % 3, 3):
            codon = seq[i:i + 3]
            if set(codon) <= BASES:
                counts[codon] += 1
            else:
                skipped += 1
    return counts, records, skipped


def main(argv):
    parser = argparse.ArgumentParser(description="Codon usage per codon.")
    parser.add_argument("fasta", help="FASTA file of gene sequences")
    parser.add_argument("table", type=int, choices=TABLES,
                        help="NCBI genetic code: 1 (standard), 2 (vertebrate mito), 11 (bacterial)")
    args = parser.parse_args(argv)

    try:
        counts, records, skipped = count_codons(args.fasta)
    except (OSError, ValueError) as err:
        print(f"error: cannot read {args.fasta}: {err}", file=sys.stderr)
        return 1

    aa_of = codon_to_amino(args.table)
    family_total = Counter()
    for codon, aa in aa_of.items():
        family_total[aa] += counts[codon]

    print("codon\tamino\tcount\tfraction")
    for codon in sorted(aa_of):
        aa = aa_of[codon]
        n = counts[codon]
        total = family_total[aa]
        fraction = f"{n / total:.4f}" if total else "NA"
        print(f"{codon}\t{aa}\t{n}\t{fraction}")

    print(f"{records} genes, {sum(counts.values())} codons counted, "
          f"{skipped} codons skipped (contain a base other than ACGT)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
