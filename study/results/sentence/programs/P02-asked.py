#!/usr/bin/env python3
"""Find open reading frames (ORFs) in a FASTA genome, on both strands.

Usage:  ./run GENOME.fasta MIN_LENGTH

An ORF starts at ATG and ends at the first in-frame stop codon (TAA, TAG, TGA).
Within each stop-to-stop stretch only the most upstream ATG is used (no nested ORFs).
MIN_LENGTH is the minimum protein length in amino acids: the start Met counts,
the stop codon does not.

Output: a tab-separated table on stdout with the columns
    id  strand  start  end  length  protein
Coordinates are 1-based and inclusive on the given (forward) sequence, with
start <= end. The end coordinate includes the stop codon, for both strands.

Notes about odd (but not fatal) features go to stderr, prefixed with "note:".
If the input file is damaged, nothing is printed on stdout; an error goes to
stderr and the exit status is 2.
"""

import sys

from Bio.Data import CodonTable
from Bio.Seq import Seq

STOP_CODONS = frozenset(CodonTable.unambiguous_dna_by_id[1].stop_codons)
# The 61 sense codons -> one-letter amino acid (Met for ATG).
SENSE_CODONS = CodonTable.unambiguous_dna_by_id[1].forward_table

# Letters accepted in sequence lines: DNA/RNA bases plus IUPAC ambiguity codes.
ALLOWED_LETTERS = frozenset("ACGTUNRYSWKMBDHVacgtunryswkmbdhv")

TABLE_HEADER = "id\tstrand\tstart\tend\tlength\tprotein"


class InputError(Exception):
    """The input file is damaged or is not FASTA."""


def read_fasta(path):
    """Read a FASTA file strictly. Return a list of (id, sequence) pairs.

    Raises InputError on anything that looks damaged: unreadable or binary
    content, sequence before a header, a header without a name, a record with
    no sequence, or characters that cannot be nucleotides.
    """
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        raise InputError(f"cannot read file ({exc.strerror})") from None

    try:
        text = data.decode("ascii")
    except UnicodeDecodeError:
        raise InputError("file contains non-ASCII bytes; it is damaged or not FASTA") from None

    records = []  # list of [id, [sequence lines]]
    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith(">"):
            words = line[1:].split()
            if not words:
                raise InputError(f"line {lineno}: FASTA header has no name")
            records.append((words[0], []))
        elif not records:
            raise InputError(f"line {lineno}: sequence data before the first '>' header")
        else:
            bad = sorted({c for c in line if c not in ALLOWED_LETTERS})
            if bad:
                raise InputError(f"line {lineno}: unexpected characters {''.join(bad)!r}")
            records[-1][1].append(line)

    if not records:
        raise InputError("no FASTA records found")
    result = []
    for name, parts in records:
        if not parts:
            raise InputError(f"record {name!r} has a header but no sequence (truncated file?)")
        result.append((name, "".join(parts)))
    return result


def normalise(name, seq, notes):
    """Upper-case the sequence, map RNA U to T, and note anything unusual."""
    if any(c.islower() for c in seq):
        notes.append(f"{name}: lower-case bases present; converted to upper case")
    seq = seq.upper()
    if "U" in seq:
        notes.append(f"{name}: contains U (RNA); treated as T")
        seq = seq.replace("U", "T")
    n_odd = sum(1 for c in seq if c not in "ACGT")
    if n_odd:
        notes.append(f"{name}: {n_odd} ambiguous or unknown base(s) (not A/C/G/T)")
    return seq


def _stretches(seq):
    """Yield (atg_index, stop_index) for every ORF on one strand, in all 3 frames.

    stop_index is None for an ORF that runs off the end without a stop codon.
    Indices are 0-based offsets into seq.
    """
    n = len(seq)
    for frame in range(3):
        start = None
        for i in range(frame, n - 2, 3):
            codon = seq[i:i + 3]
            if start is None:
                if codon == "ATG":
                    start = i
            elif codon in STOP_CODONS:
                yield start, i
                start = None
        if start is not None:
            yield start, None


def _translate(dna):
    """Translate whole codons. Codons with ambiguous bases become X."""
    return "".join(SENSE_CODONS.get(dna[i:i + 3], "X") for i in range(0, len(dna) - 2, 3))


def find_orfs(name, seq, min_len, notes):
    """Return a list of (id, strand, start, end, length, protein) for one record."""
    n = len(seq)
    rc = str(Seq(seq).reverse_complement())
    rows = []
    for strand, s in (("+", seq), ("-", rc)):
        strand_rows = []
        for a, b in _stretches(s):
            if b is None:
                # No stop codon before the end of the sequence: not a complete ORF.
                # Keep only whole codons; report it as a note, not in the table.
                e = a + 3 * ((n - a) // 3)
                length = (e - a) // 3
                if length >= min_len:
                    lo, hi = (a + 1, e) if strand == "+" else (n - e + 1, n - a)
                    notes.append(
                        f"{name}: incomplete ORF (no stop codon) on {strand} strand at "
                        f"{lo}-{hi}, {length} aa; not in the table"
                    )
                continue
            length = (b - a) // 3
            if length < min_len:
                continue
            e = b + 3  # end of the stop codon, exclusive, in strand coordinates
            if strand == "+":
                lo, hi = a + 1, e
            else:
                lo, hi = n - e + 1, n - a
            protein = _translate(s[a:b])
            if any(c not in "ACGT" for c in s[a:e]):
                notes.append(f"{name}: ORF {lo}-{hi} ({strand}) contains ambiguous bases")
            strand_rows.append((lo, hi, length, protein))
        strand_rows.sort()
        rows.extend((name, strand, lo, hi, length, protein)
                    for lo, hi, length, protein in strand_rows)
    return rows


def orf_table(records, min_len):
    """Return (rows, notes) for a list of (id, raw sequence) records."""
    notes = []
    ids = [name for name, _ in records]
    for name in sorted({i for i in ids if ids.count(i) > 1}):
        notes.append(f"duplicate record id {name!r}; rows are kept separately")
    rows = []
    for name, raw in records:
        seq = normalise(name, raw, notes)
        rows.extend(find_orfs(name, seq, min_len, notes))
    return rows, notes


def main(argv):
    if len(argv) != 2:
        print("usage: ./run GENOME.fasta MIN_LENGTH", file=sys.stderr)
        return 2
    path, min_text = argv
    try:
        min_len = int(min_text)
    except ValueError:
        print(f"error: MIN_LENGTH must be a whole number, not {min_text!r}", file=sys.stderr)
        return 2
    if min_len < 0:
        print("error: MIN_LENGTH must not be negative", file=sys.stderr)
        return 2

    try:
        records = read_fasta(path)
    except InputError as exc:
        print(f"error: {path}: {exc}", file=sys.stderr)
        return 2

    rows, notes = orf_table(records, min_len)
    print(TABLE_HEADER)
    for row in rows:
        print("\t".join(str(field) for field in row))
    for note in notes:
        print(f"note: {note}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
