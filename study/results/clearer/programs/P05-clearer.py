#!/usr/bin/env python3
"""Compare a reference gene with a patient sample of the same length.

Usage: ./run reference.fasta sample.fasta

Writes a tab-separated table (stdout) with one row per codon that differs:
codon number, reference codon, sample codon, amino-acid change, effect.
Notes about unusual but valid input go to stderr.
Damaged input stops the program with exit status 1.
"""
import sys

from Bio import SeqIO
from Bio.Seq import Seq

# IUPAC nucleotide letters (A, C, G, T, plus U which is converted to T).
ALLOWED = set("ACGTURYSWKMBDHVN")
AMBIGUOUS = set("RYSWKMBDHVN")  # anything other than plain A, C, G, T


class InputError(Exception):
    """The input file is damaged or cannot be compared."""


def read_gene(path, label, notes):
    """Return the uppercase DNA sequence of the single FASTA record in path."""
    try:
        with open(path, encoding="utf-8") as handle:
            records = list(SeqIO.parse(handle, "fasta"))
    except FileNotFoundError:
        raise InputError(f"{label}: file not found: {path}")
    except (ValueError, UnicodeDecodeError) as exc:
        raise InputError(f"{label}: not readable as FASTA ({exc})")

    if not records:
        raise InputError(f"{label}: no FASTA record found")
    if len(records) > 1:
        raise InputError(
            f"{label}: {len(records)} FASTA records found; expected exactly one gene"
        )

    raw = str(records[0].seq)
    if not raw:
        raise InputError(f"{label}: sequence is empty")
    if raw != raw.upper():
        notes.append(f"{label}: contains lowercase letters; treated as uppercase")
    seq = raw.upper()

    bad = sorted(set(seq) - ALLOWED)
    if bad:
        raise InputError(
            f"{label}: sequence contains characters that are not nucleotides: "
            + " ".join(repr(c) for c in bad)
        )

    if "U" in seq:
        if "T" in seq:
            raise InputError(f"{label}: contains both U and T; cannot tell DNA from RNA")
        notes.append(f"{label}: contains U (RNA); treated as T")
        seq = seq.replace("U", "T")

    n_amb = sum(1 for c in seq if c in AMBIGUOUS)
    if n_amb:
        notes.append(f"{label}: {n_amb} ambiguous base(s); affected codons marked 'unclear'")
    return seq


def translate_codon(codon):
    """Amino acid for a 3-letter codon (X if ambiguous, * for stop)."""
    return str(Seq(codon).translate(table=1))


def classify(codon_ref, codon_sam, aa_ref, aa_sam):
    """Return the effect label for one differing codon."""
    if any(c in AMBIGUOUS for c in codon_ref + codon_sam):
        return "unclear (ambiguous base)"
    if aa_ref == aa_sam:
        return "synonymous"
    if aa_sam == "*":
        return "nonsense"
    if aa_ref == "*":
        return "stop-loss"
    return "missense"


def compare(ref, sam, notes):
    """Return the list of result rows for the differing codons."""
    if len(ref) != len(sam):
        raise InputError(
            f"sequences differ in length (reference {len(ref)}, sample {len(sam)}); "
            "only same-length substitutions can be compared"
        )

    if ref == sam:
        notes.append("the two sequences are identical; no changes")
        return []

    if len(ref) % 3:
        notes.append(
            f"length {len(ref)} is not a multiple of 3; "
            f"the last {len(ref) % 3} base(s) do not form a full codon"
        )

    n_full = len(ref) // 3
    rows = []
    for i in range(n_full):
        cr = ref[3 * i: 3 * i + 3]
        cs = sam[3 * i: 3 * i + 3]
        if cr == cs:
            continue
        ar = translate_codon(cr)
        as_ = translate_codon(cs)
        effect = classify(cr, cs, ar, as_)
        rows.append((i + 1, cr, cs, f"{ar}{i + 1}{as_}", effect))

    # Differences in the trailing partial codon cannot be translated.
    tail_start = 3 * n_full
    if tail_start < len(ref) and ref[tail_start:] != sam[tail_start:]:
        rows.append((n_full + 1, ref[tail_start:], sam[tail_start:], "-",
                     "not translated (incomplete codon)"))

    # Internal stop codons are worth telling the scientist about.
    for label, seq in (("reference", ref), ("sample", sam)):
        stops = [
            i + 1
            for i in range(n_full - 1)
            if translate_codon(seq[3 * i: 3 * i + 3]) == "*"
        ]
        if stops:
            notes.append(
                f"{label}: internal stop codon(s) at codon {', '.join(map(str, stops))}"
            )
    return rows


def main(argv):
    if len(argv) != 2:
        print("usage: ./run reference.fasta sample.fasta", file=sys.stderr)
        return 2

    notes = []
    try:
        ref = read_gene(argv[0], "reference", notes)
        sam = read_gene(argv[1], "sample", notes)
        rows = compare(ref, sam, notes)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    out = ["codon\treference\tsample\tchange\teffect"]
    out += ["\t".join(str(x) for x in row) for row in rows]
    sys.stdout.write("\n".join(out) + "\n")

    for note in notes:
        print(f"note: {note}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
