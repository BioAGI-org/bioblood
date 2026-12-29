"""Summarise each protein in a FASTA file.

For every record, print one tab-separated line with:
  id          first word of the FASTA header
  length      number of residues (trailing stop codons '*' are not counted)
  weight      molecular weight in Daltons, average isotope masses
  gravy       GRAVY score, Kyte-Doolittle hydropathy averaged over residues
  aromaticity fraction of residues that are F, W or Y
  extinction  molar extinction coefficient at 280 nm, M^-1 cm^-1,
              assuming cysteines are paired into cystines

Records that cannot be scored (empty, or containing letters that are not
one of the 20 standard amino acids) keep their row, with NA in the values
and a warning on stderr.
"""

import sys

from Bio import SeqIO
from Bio.Data import IUPACData
from Bio.SeqUtils.ProtParam import ProteinAnalysis

HEADER = ["id", "length", "weight", "gravy", "aromaticity", "extinction"]
STANDARD = set(IUPACData.protein_letters)


def clean(raw):
    """Remove whitespace, upper-case, and drop trailing stop codons."""
    seq = "".join(str(raw).split()).upper()
    return seq.rstrip("*")


def summarise(seq):
    """Return the four formatted values for one cleaned sequence, or raise ValueError."""
    if not seq:
        raise ValueError("empty sequence")
    bad = sorted(set(seq) - STANDARD)
    if bad:
        raise ValueError("non-standard residues: " + " ".join(bad))
    pa = ProteinAnalysis(seq)
    _reduced, with_cystines = pa.molar_extinction_coefficient()
    return [
        f"{pa.molecular_weight():.2f}",
        f"{pa.gravy():.4f}",
        f"{pa.aromaticity():.4f}",
        f"{with_cystines:d}",
    ]


def main(argv):
    if len(argv) != 2:
        print("usage: ./run PROTEINS.FASTA", file=sys.stderr)
        return 2
    path = argv[1]

    try:
        records = list(SeqIO.parse(path, "fasta"))
    except OSError as err:
        print(f"error: cannot read {path}: {err.strerror}", file=sys.stderr)
        return 1
    except ValueError as err:
        print(f"error: {path} is not a readable FASTA file: {err}", file=sys.stderr)
        return 1

    if not records:
        print(f"warning: no FASTA records found in {path}", file=sys.stderr)

    print("\t".join(HEADER))
    for record in records:
        seq = clean(record.seq)
        try:
            values = summarise(seq)
        except ValueError as err:
            print(f"warning: {record.id}: {err}; values set to NA", file=sys.stderr)
            values = ["NA"] * 4
        print("\t".join([record.id, str(len(seq)), *values]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
