"""Codon usage and synonymous-codon share for coding sequences in a FASTA file.

Usage: ./run genes.fasta TABLE   (TABLE = NCBI genetic code: 1, 2 or 11)

Prints a tab-separated table with one row per codon (all 64, alphabetical):
    codon  amino  count  fraction
where fraction is count / (total count of all codons for the same amino acid,
stop codons grouped as '*'), printed to 4 decimals, or NA if that total is 0.
A short summary goes to stderr so stdout stays clean for piping.
"""

import argparse
import sys
from collections import Counter

from Bio import SeqIO
from Bio.Data import CodonTable

GENETIC_CODES = (1, 2, 11)
BASES = frozenset("ACGT")
ALL_CODONS = sorted(a + b + c for a in "ACGT" for b in "ACGT" for c in "ACGT")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Count codon usage in FASTA coding sequences and show how "
        "synonymous codons share each amino acid."
    )
    parser.add_argument("fasta", help="FASTA file of coding sequences")
    parser.add_argument(
        "table",
        type=int,
        choices=GENETIC_CODES,
        metavar="TABLE",
        help="NCBI genetic code: 1 (standard), 2 (vertebrate mitochondrial) "
        "or 11 (bacterial, archaeal and plant plastid)",
    )
    return parser.parse_args(argv)


def count_codons(path):
    """Count in-frame codons (frame 1 of each record). Returns a summary too."""
    counts = Counter()
    records = 0
    skipped = 0  # triplets containing anything other than A, C, G, T
    partial = 0  # records whose length is not a multiple of 3
    for record in SeqIO.parse(path, "fasta"):
        records += 1
        seq = str(record.seq).upper()
        if len(seq) % 3:
            partial += 1
        for i in range(0, len(seq) - len(seq) % 3, 3):
            codon = seq[i : i + 3]
            if set(codon) <= BASES:
                counts[codon] += 1
            else:
                skipped += 1
    return counts, {"records": records, "skipped": skipped, "partial": partial}


def codon_to_amino(table_id):
    """Map each of the 64 codons to its amino acid letter, or '*' for stop."""
    code = CodonTable.unambiguous_dna_by_id[table_id]
    mapping = dict(code.forward_table)
    for stop in code.stop_codons:
        mapping[stop] = "*"
    if len(mapping) != 64 or set(mapping) != set(ALL_CODONS):
        raise RuntimeError(f"genetic code {table_id} does not cover all 64 codons")
    return mapping


def usage_rows(counts, mapping):
    """Return (codon, amino, count, fraction_text) rows in codon order."""
    totals = Counter()
    for codon in ALL_CODONS:
        totals[mapping[codon]] += counts.get(codon, 0)
    rows = []
    for codon in ALL_CODONS:
        amino = mapping[codon]
        count = counts.get(codon, 0)
        total = totals[amino]
        fraction = f"{count / total:.4f}" if total else "NA"
        rows.append((codon, amino, count, fraction))
    return rows


def main(argv=None):
    args = parse_args(argv)
    try:
        counts, summary = count_codons(args.fasta)
    except OSError as exc:
        print(f"error: cannot read {args.fasta}: {exc.strerror}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"error: cannot parse {args.fasta} as FASTA: {exc}", file=sys.stderr)
        return 1

    mapping = codon_to_amino(args.table)
    print("codon\tamino\tcount\tfraction")
    for codon, amino, count, fraction in usage_rows(counts, mapping):
        print(f"{codon}\t{amino}\t{count}\t{fraction}")

    print(
        f"# genetic code {args.table}: {summary['records']} records, "
        f"{sum(counts.values())} codons counted, "
        f"{summary['skipped']} triplets skipped (contain non-ACGT), "
        f"{summary['partial']} records with a partial trailing codon ignored",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
