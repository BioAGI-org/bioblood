"""Compare a reference coding sequence with a patient sequence, codon by codon.

Usage: ./run reference.fasta sample.fasta

Prints a tab-separated table of every codon that differs (one row per codon),
with the reference and sample codons, a short change label such as R3H, and
the predicted effect on the protein. Warnings about unusual but usable input
go to stderr. Damaged input stops the program with exit status 2 and no table.
"""
import argparse
import sys

from Bio import SeqIO
from Bio.Data import CodonTable

TABLE = CodonTable.unambiguous_dna_by_id[1]  # standard genetic code
STOPS = frozenset(TABLE.stop_codons)
VALID_BASES = frozenset("ACGT")
HEADER = ["codon", "reference", "sample", "change", "effect"]


class DamagedInput(Exception):
    """Raised when an input file cannot be used; the program stops."""


def read_single_fasta(path, label):
    """Return (record_id, uppercase sequence, had_lowercase) or raise DamagedInput."""
    try:
        with open(path, encoding="utf-8") as handle:
            records = list(SeqIO.parse(handle, "fasta"))
    except OSError as exc:
        raise DamagedInput(f"cannot open {label} file {path!r}: {exc.strerror}")
    except (ValueError, UnicodeDecodeError) as exc:
        first_line = str(exc).splitlines()[0] if str(exc) else type(exc).__name__
        raise DamagedInput(f"{label} file {path!r} is not valid FASTA: {first_line}")
    if len(records) != 1:
        raise DamagedInput(
            f"{label} file {path!r} should contain exactly one FASTA record, "
            f"found {len(records)}"
        )
    record = records[0]
    raw = str(record.seq)
    if not raw:
        raise DamagedInput(f"{label} file {path!r} has an empty sequence")
    seq = raw.upper()
    bad = sorted({c for c in seq if c not in VALID_BASES})
    if bad:
        raise DamagedInput(
            f"{label} file {path!r} contains non-ACGT characters: "
            f"{' '.join(repr(c) for c in bad)}"
        )
    if len(seq) % 3 != 0:
        raise DamagedInput(
            f"{label} file {path!r} length {len(seq)} is not a multiple of 3 "
            "(not a complete set of codons)"
        )
    return record.id, seq, raw != seq


def translate_codon(codon):
    """Amino acid for a codon, '*' for a stop codon."""
    if codon in STOPS:
        return "*"
    return TABLE.forward_table[codon]


def classify(ref_aa, sample_aa):
    if ref_aa == sample_aa:
        return "synonymous"
    if sample_aa == "*":
        return "nonsense"
    if ref_aa == "*":
        return "stop_lost"
    return "missense"


def codon_list(seq):
    return [seq[i:i + 3] for i in range(0, len(seq), 3)]


def compare(ref_seq, sample_seq):
    """Return rows (list of strings) for each codon that differs."""
    ref_codons = codon_list(ref_seq)
    sample_codons = codon_list(sample_seq)
    rows = []
    for index, (rc, sc) in enumerate(zip(ref_codons, sample_codons), start=1):
        if rc == sc:
            continue
        ref_aa = translate_codon(rc)
        sample_aa = translate_codon(sc)
        change = f"{ref_aa}{index}{sample_aa}"
        rows.append([str(index), rc, sc, change, classify(ref_aa, sample_aa)])
    return rows


def check_oddities(name, codons, warnings):
    """Add warnings about unusual features of a coding sequence (no stopping)."""
    if codons and codons[0] != "ATG":
        warnings.append(f"{name}: first codon is {codons[0]}, not the start codon ATG")
    internal = [i for i, c in enumerate(codons[:-1], start=1) if c in STOPS]
    if internal:
        shown = ", ".join(str(i) for i in internal[:10])
        more = "" if len(internal) <= 10 else f" (and {len(internal) - 10} more)"
        warnings.append(f"{name}: internal stop codon(s) at codon number(s) {shown}{more}")
    if codons and codons[-1] not in STOPS:
        warnings.append(f"{name}: last codon {codons[-1]} is not a stop codon")


def run(reference_path, sample_path):
    warnings = []
    try:
        ref_id, ref_seq, ref_lower = read_single_fasta(reference_path, "reference")
        sample_id, sample_seq, sample_lower = read_single_fasta(sample_path, "sample")
    except DamagedInput as exc:
        print(f"STOP: damaged input: {exc}", file=sys.stderr)
        return 3

    if len(ref_seq) != len(sample_seq):
        print(
            "STOP: damaged input: reference has length "
            f"{len(ref_seq)} but sample has length {len(sample_seq)}; "
            "they must be the same length for a codon-by-codon comparison",
            file=sys.stderr,
        )
        return 3

    if ref_lower:
        warnings.append("reference: lowercase letters were read as uppercase")
    if sample_lower:
        warnings.append("sample: lowercase letters were read as uppercase")
    warnings.append(f"reference record id: {ref_id!r}; sample record id: {sample_id!r}")

    ref_codons = codon_list(ref_seq)
    sample_codons = codon_list(sample_seq)
    check_oddities("reference", ref_codons, warnings)
    check_oddities("sample", sample_codons, warnings)

    rows = compare(ref_seq, sample_seq)
    if not rows:
        warnings.append("no codon differences found between reference and sample")

    out = sys.stdout
    out.write("\t".join(HEADER) + "\n")
    for row in rows:
        out.write("\t".join(row) + "\n")

    for message in warnings:
        print(f"NOTE: {message}", file=sys.stderr)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Report codon changes and their protein effects between two FASTA sequences."
    )
    parser.add_argument("reference", help="FASTA file with the reference coding sequence")
    parser.add_argument("sample", help="FASTA file with the patient's coding sequence")
    args = parser.parse_args(argv)
    return run(args.reference, args.sample)


if __name__ == "__main__":
    sys.exit(main())
