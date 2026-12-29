"""Compare a reference gene with a patient sample, codon by codon.

Usage: ./run reference.fasta sample.fasta

Writes a tab-separated table to stdout (one row per changed codon) and
warnings to stderr. Exits with status 1, writing nothing to stdout, if a
file is damaged or the two sequences cannot be compared codon by codon.
See ASSUMPTIONS.md for the decisions behind each rule.
"""

import io
import sys

from Bio import SeqIO
from Bio.Seq import Seq

VALID = set("ACGT")
HEADER = ["codon", "reference", "sample", "change", "effect"]


class DamagedInput(Exception):
    """Raised when an input file is damaged or the pair cannot be compared."""


def warn(msg):
    print("warning: " + msg, file=sys.stderr)


def read_one_record(path):
    """Return (record_id, uppercase sequence string) from a single-record FASTA file."""
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        raise DamagedInput(f"{path}: cannot read file ({exc.strerror})")

    if not raw.strip():
        raise DamagedInput(f"{path}: file is empty")
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        raise DamagedInput(f"{path}: file contains non-ASCII bytes; not a plain FASTA file")
    if "\r" in text:
        warn(f"{path}: contains carriage returns (Windows line endings); they were ignored")
        text = text.replace("\r\n", "\n").replace("\r", "\n")
    if not text.lstrip().startswith(">"):
        raise DamagedInput(f"{path}: does not start with a '>' FASTA header line")

    try:
        records = list(SeqIO.parse(io.StringIO(text), "fasta"))
    except ValueError as exc:
        raise DamagedInput(f"{path}: cannot parse as FASTA ({exc})")

    if len(records) != 1:
        raise DamagedInput(f"{path}: expected exactly one FASTA record, found {len(records)}")
    rec = records[0]
    seq = str(rec.seq)
    if not seq:
        raise DamagedInput(f"{path}: record '{rec.id}' has no sequence")

    if any(c.islower() for c in seq):
        warn(f"{path}: contains lowercase bases; converted to uppercase")
    seq = seq.upper()

    bad = [(i + 1, c) for i, c in enumerate(seq) if c not in VALID]
    if bad:
        shown = ", ".join(f"{c!r} at position {p}" for p, c in bad[:10])
        more = f" (and {len(bad) - 10} more)" if len(bad) > 10 else ""
        raise DamagedInput(f"{path}: non-ACGT characters: {shown}{more}")

    return rec.id, seq


def codons(seq):
    return [seq[i:i + 3] for i in range(0, len(seq), 3)]


def translate_codon(codon):
    return str(Seq(codon).translate(table=1))


def check_protein_features(label, aa):
    """Warn about odd features of a translated sequence (not fatal)."""
    if aa and aa[0] != "M":
        warn(f"{label}: sequence does not start with ATG (starts with {aa[0]})")
    internal = [i + 1 for i, a in enumerate(aa[:-1]) if a == "*"]
    if internal:
        shown = ", ".join(str(n) for n in internal[:10])
        more = f" (and {len(internal) - 10} more)" if len(internal) > 10 else ""
        warn(f"{label}: internal stop codon(s) at codon number(s) {shown}{more}")
    if aa and aa[-1] != "*":
        warn(f"{label}: does not end with a stop codon")


def classify(ref_aa, sam_aa):
    if ref_aa == sam_aa:
        return "synonymous"
    if sam_aa == "*":
        return "nonsense"
    if ref_aa == "*":
        return "stop-loss"
    return "missense"


def compare(ref_seq, sam_seq):
    """Return a list of row tuples for each codon that differs."""
    ref_cod = codons(ref_seq)
    sam_cod = codons(sam_seq)
    ref_aa = [translate_codon(c) for c in ref_cod]
    sam_aa = [translate_codon(c) for c in sam_cod]

    rows = []
    for i, (rc, sc) in enumerate(zip(ref_cod, sam_cod)):
        if rc == sc:
            continue
        num = i + 1
        ra, sa = ref_aa[i], sam_aa[i]
        change = f"{ra}{num}{sa}"
        rows.append((str(num), rc, sc, change, classify(ra, sa)))
    return rows


def run(ref_path, sam_path):
    ref_id, ref_seq = read_one_record(ref_path)
    sam_id, sam_seq = read_one_record(sam_path)

    if len(ref_seq) != len(sam_seq):
        raise DamagedInput(
            f"sequences have different lengths (reference {len(ref_seq)}, "
            f"sample {len(sam_seq)}); they cannot be compared codon by codon "
            "(possible insertion or deletion, or truncation)"
        )
    if len(ref_seq) % 3 != 0:
        raise DamagedInput(
            f"sequence length {len(ref_seq)} is not a multiple of 3; "
            "the last codon is incomplete"
        )

    ref_aa = [translate_codon(c) for c in codons(ref_seq)]
    sam_aa = [translate_codon(c) for c in codons(sam_seq)]
    check_protein_features(f"reference '{ref_id}'", ref_aa)
    check_protein_features(f"sample '{sam_id}'", sam_aa)

    rows = compare(ref_seq, sam_seq)
    if not rows:
        warn("the two sequences are identical; no codons changed")
    return rows


def main(argv):
    if len(argv) != 2:
        print("usage: ./run reference.fasta sample.fasta", file=sys.stderr)
        return 2
    try:
        rows = run(argv[0], argv[1])
    except DamagedInput as exc:
        print(f"error: {exc}", file=sys.stderr)
        print("error: stopping; no comparison written", file=sys.stderr)
        return 1

    out = sys.stdout
    out.write("\t".join(HEADER) + "\n")
    for row in rows:
        out.write("\t".join(row) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
