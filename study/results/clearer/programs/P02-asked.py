#!/usr/bin/env python3
"""Find open reading frames (ORFs) in a FASTA genome, on both strands.

Usage:  ./run GENOME.fasta MIN_LENGTH

An ORF starts at an ATG and runs to the first in-frame stop codon
(TAA, TAG or TGA). The stop codon is included in the coordinates but not
in the protein. Only the outermost ATG of each ORF is reported, i.e. the
first ATG after the previous in-frame stop. MIN_LENGTH is the minimum
protein length in amino acids (stop not counted).

Output is tab-separated on stdout, one row per ORF:
    id  strand  start  end  length  protein
Coordinates are 1-based and inclusive on the forward sequence. On the
minus strand, start is the lower coordinate and end the higher one; the
ATG is at `end` and the stop codon at `start`.

If the file is damaged, nothing is written to stdout, a message goes to
stderr and the exit code is 2. Oddities are reported as warnings on stderr.
"""
import sys

from Bio.Data import CodonTable
from Bio.Seq import Seq

START_CODON = "ATG"
STOP_CODONS = frozenset(CodonTable.unambiguous_dna_by_id[1].stop_codons)
ACGT = frozenset("ACGT")
# IUPAC nucleotide codes. N and the ambiguity codes are allowed (with a warning).
IUPAC = frozenset("ACGTNRYKMSWBDHV")

EXIT_OK = 0
EXIT_DAMAGED = 2
HEADER = "id\tstrand\tstart\tend\tlength\tprotein"


class DamagedFileError(Exception):
    """The FASTA file looks corrupt or truncated; stop without output."""


def read_fasta(path):
    """Parse and validate a FASTA file.

    Returns (records, warnings). records is a list of (id, sequence) with the
    sequence in upper case. Raises DamagedFileError if the file is damaged.
    """
    with open(path, "rb") as fh:
        raw = fh.read()
    if not raw:
        raise DamagedFileError("file is empty")
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError as exc:
        raise DamagedFileError(
            f"non-ASCII byte at file offset {exc.start}; not FASTA text"
        ) from None

    warnings = []
    records = []  # each: dict with id, header_line, parts, lower, ambiguous
    crlf_lines = 0
    for lineno, line in enumerate(text.split("\n"), start=1):
        if line.endswith("\r"):
            line = line[:-1]
            crlf_lines += 1
        line = line.strip()
        if not line:
            continue
        if line.startswith(">"):
            words = line[1:].split()
            rec_id = words[0] if words else f"unnamed_record_{len(records) + 1}"
            if not words:
                warnings.append(f"line {lineno}: header has no id, named {rec_id}")
            records.append(
                {"id": rec_id, "header_line": lineno, "parts": [], "lower": 0, "ambiguous": 0}
            )
            continue
        if not records:
            raise DamagedFileError(
                f"line {lineno}: sequence data before the first '>' header"
            )
        rec = records[-1]
        for col, ch in enumerate(line, start=1):
            up = ch.upper()
            if up not in IUPAC:
                raise DamagedFileError(
                    f"line {lineno}, column {col}: unexpected character {ch!r} "
                    f"in sequence of {rec['id']}"
                )
            if ch != up:
                rec["lower"] += 1
            if up not in ACGT:
                rec["ambiguous"] += 1
        rec["parts"].append(line.upper())

    if not records:
        raise DamagedFileError("no '>' header found; not a FASTA file")

    seen = set()
    out = []
    for rec in records:
        seq = "".join(rec["parts"])
        if not seq:
            raise DamagedFileError(
                f"record {rec['id']} (line {rec['header_line']}) has a header but no "
                "sequence; the file may be truncated"
            )
        if rec["id"] in seen:
            warnings.append(f"duplicate record id {rec['id']!r}")
        seen.add(rec["id"])
        if rec["lower"]:
            warnings.append(f"{rec['id']}: {rec['lower']} lower-case bases (treated as upper case)")
        if rec["ambiguous"]:
            warnings.append(
                f"{rec['id']}: {rec['ambiguous']} ambiguous bases (N or IUPAC codes); "
                "ORFs cannot span them"
            )
        out.append((rec["id"], seq))
    if crlf_lines:
        warnings.append(f"file has Windows (CRLF) line endings on {crlf_lines} lines; handled")
    return out, warnings


def scan_strand(s):
    """Find ORFs on one strand string s, in all three frames.

    Returns (hits, unterminated). hits is a list of (start, stop_end) with
    0-based start and exclusive stop_end on s. unterminated counts ORFs
    still open at the end of s, which are not reported.
    """
    hits = []
    unterminated = 0
    for frame in range(3):
        start = None
        for i in range(frame, len(s) - 2, 3):
            codon = s[i : i + 3]
            if not all(c in ACGT for c in codon):
                start = None  # an ambiguous base breaks the ORF
                continue
            if codon in STOP_CODONS:
                if start is not None:
                    hits.append((start, i + 3))
                start = None
            elif start is None and codon == START_CODON:
                start = i
        if start is not None:
            unterminated += 1
    hits.sort()
    return hits, unterminated


def find_orfs(seq, min_len):
    """Return (rows, unterminated) for one sequence. Rows are tuples for output."""
    n = len(seq)
    rc = str(Seq(seq).reverse_complement())
    rows = []
    unterminated = 0
    for strand, s in (("+", seq), ("-", rc)):
        hits, open_count = scan_strand(s)
        unterminated += open_count
        for start, stop_end in hits:
            protein = str(Seq(s[start : stop_end - 3]).translate(table=1))
            length = len(protein)
            if length < min_len:
                continue
            if strand == "+":
                low, high = start + 1, stop_end
            else:
                # Map back to forward coordinates: rc index k is forward index n-1-k.
                low, high = n - stop_end + 1, n - start
            rows.append((strand, low, high, length, protein))
    rows.sort(key=lambda r: (r[0] != "+", r[1]))
    return rows, unterminated


def main(argv):
    if len(argv) != 2:
        print("usage: ./run GENOME.fasta MIN_LENGTH", file=sys.stderr)
        return EXIT_DAMAGED
    path, min_text = argv
    try:
        min_len = int(min_text)
    except ValueError:
        print(f"error: MIN_LENGTH must be a whole number, got {min_text!r}", file=sys.stderr)
        return EXIT_DAMAGED
    if min_len < 0:
        print("error: MIN_LENGTH must not be negative", file=sys.stderr)
        return EXIT_DAMAGED

    try:
        records, warnings = read_fasta(path)
    except DamagedFileError as exc:
        print(f"error: {path} is damaged: {exc}", file=sys.stderr)
        return EXIT_DAMAGED
    except OSError as exc:
        print(f"error: cannot read {path}: {exc.strerror}", file=sys.stderr)
        return EXIT_DAMAGED

    all_rows = []
    for rec_id, seq in records:
        rows, unterminated = find_orfs(seq, min_len)
        if unterminated:
            warnings.append(
                f"{rec_id}: {unterminated} ORF(s) open at the end of the sequence "
                "(no stop codon) were not reported"
            )
        all_rows.extend((rec_id,) + row for row in rows)

    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    print(HEADER)
    for rec_id, strand, low, high, length, protein in all_rows:
        print(rec_id, strand, low, high, length, protein, sep="\t")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
