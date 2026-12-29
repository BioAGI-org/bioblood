"""Find open reading frames (ATG ... stop) in a FASTA genome, on both strands.

Usage:  ./run genome.fasta MIN_LENGTH

stdout: tab-separated table (id, strand, start, end, length, protein)
stderr: notes about unusual-but-valid input, and errors
exit:   0 ok, 1 damaged or unreadable input, 2 bad command line
"""

import argparse
import re
import sys

from Bio.Seq import Seq

# Nucleotide letters accepted after upper-casing (IUPAC DNA codes).
IUPAC_DNA = set("ACGTNRYSWKMBDHV")
# A complete ORF: a Met, then any non-stop residues, then a stop ('*').
# finditer() therefore finds the first ATG after each stop, i.e. the longest ORF.
ORF_RE = re.compile(r"M[^*]*\*")
HEADER = "id\tstrand\tstart\tend\tlength\tprotein"


class DamagedInput(Exception):
    """The FASTA file is damaged; nothing should be reported from it."""


def parse_fasta(data, source):
    """Parse and check the whole file before any results are produced.

    Returns (records, notes): records is a list of (id, sequence) with the
    sequence upper-cased and U changed to T; notes is a list of strings
    describing unusual-but-valid features. Raises DamagedInput on damage.
    """
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError as exc:
        raise DamagedInput(
            f"{source}: non-text byte at offset {exc.start}; not a FASTA file"
        ) from None

    records = []  # each: [id, [sequence chunks], header line number]
    notes = []
    lower_lines = 0
    rna_lines = 0
    spaced_lines = 0
    current = None

    for lineno, raw in enumerate(text.split("\n"), 1):
        stripped = raw.strip()
        if not stripped:
            continue  # blank lines are ignored
        if stripped.startswith(">"):
            words = stripped[1:].split()
            if not words:
                raise DamagedInput(f"{source}: line {lineno}: header has no identifier")
            current = [words[0], [], lineno]
            records.append(current)
            continue
        if current is None:
            raise DamagedInput(
                f"{source}: line {lineno}: sequence data before the first '>' header"
            )
        seq = "".join(stripped.split())
        if len(seq) != len(stripped):
            spaced_lines += 1
        if any(c.islower() for c in seq):
            lower_lines += 1
        upper = seq.upper()
        bad = sorted(set(upper) - IUPAC_DNA - {"U"})
        if bad:
            raise DamagedInput(
                f"{source}: line {lineno}: unexpected character(s) "
                f"{', '.join(repr(c) for c in bad)} in sequence"
            )
        if "U" in upper:
            rna_lines += 1
            upper = upper.replace("U", "T")
        current[1].append(upper)

    if not records:
        raise DamagedInput(f"{source}: no '>' records found (file empty or not FASTA)")

    if spaced_lines:
        notes.append(f"{spaced_lines} sequence line(s) had spaces/tabs inside; they were removed")
    if lower_lines:
        notes.append(f"{lower_lines} sequence line(s) were lower case; read as upper case")
    if rna_lines:
        notes.append(f"{rna_lines} sequence line(s) contained U; read as T")

    result = []
    for name, chunks, _lineno in records:
        seq = "".join(chunks)
        if not seq:
            notes.append(f"record '{name}' has no sequence; skipped")
            continue
        ambiguous = len(seq) - sum(seq.count(b) for b in "ACGT")
        if ambiguous:
            notes.append(
                f"record '{name}' has {ambiguous} ambiguous base(s) (not A/C/G/T); "
                "ORFs covering them may contain X"
            )
        result.append((name, seq))
    return result, notes


def find_orfs(seq):
    """Return (orfs, incomplete).

    orfs: sorted list of (start, end, strand, protein), 1-based inclusive
    forward-strand coordinates (start <= end), stop codon included in the
    span but not in the protein.
    incomplete: number of ORFs that start with ATG but run off the end of
    the sequence without a stop codon (these are not reported).
    """
    n = len(seq)
    rc = str(Seq(seq).reverse_complement())
    orfs = []
    incomplete = 0
    for strand, s in (("+", seq), ("-", rc)):
        for frame in range(3):
            body = s[frame:]
            body = body[: len(body) // 3 * 3]
            if not body:
                continue
            prot = str(Seq(body).translate())
            for m in ORF_RE.finditer(prot):
                a = m.start()  # codon index of the Met
                b = m.end() - 1  # codon index of the stop
                lo = frame + 3 * a  # 0-based, on the strand being read
                hi = frame + 3 * b + 2
                if strand == "+":
                    start, end = lo + 1, hi + 1
                else:
                    start, end = n - hi, n - lo
                orfs.append((start, end, strand, prot[a:b]))
            tail = prot[prot.rfind("*") + 1:]
            if "M" in tail:
                incomplete += 1
    orfs.sort()
    return orfs, incomplete


def _nonnegative_int(value):
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not an integer: {value!r}") from None
    if number < 0:
        raise argparse.ArgumentTypeError("must be 0 or more")
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="List ATG-to-stop open reading frames on both strands of a FASTA genome."
    )
    parser.add_argument("fasta", help="input FASTA file")
    parser.add_argument(
        "min_length", type=_nonnegative_int,
        help="report only proteins with at least this many amino acids (stop not counted)",
    )
    args = parser.parse_args(argv)

    try:
        with open(args.fasta, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        print(f"error: cannot read {args.fasta}: {exc.strerror}", file=sys.stderr)
        return 1

    try:
        records, notes = parse_fasta(data, args.fasta)
    except DamagedInput as exc:
        print(f"error: damaged input: {exc}", file=sys.stderr)
        return 1

    rows = []
    incomplete_total = 0
    for name, seq in records:
        orfs, incomplete = find_orfs(seq)
        incomplete_total += incomplete
        for start, end, strand, protein in orfs:
            if len(protein) >= args.min_length:
                rows.append((name, strand, start, end, protein))
        if any("X" in p for _s, _e, _st, p in orfs):
            notes.append(f"record '{name}': some reported proteins contain X (ambiguous codons)")
    if incomplete_total:
        notes.append(
            f"{incomplete_total} ATG start(s) ran off a sequence end with no stop; not reported"
        )

    for note in notes:
        print(f"note: {note}", file=sys.stderr)

    out = [HEADER]
    for name, strand, start, end, protein in rows:
        out.append(f"{name}\t{strand}\t{start}\t{end}\t{len(protein)}\t{protein}")
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
