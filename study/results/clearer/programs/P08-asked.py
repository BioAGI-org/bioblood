"""Codon usage and synonymous-codon share for a FASTA file of genes.

Usage: ./run GENES.fasta TABLE   (TABLE = NCBI genetic code: 1, 2 or 11)

Prints a tab-separated table (stdout) with one row per codon:
  codon, amino acid (or * for stop), count, fraction of that amino acid's codons.
Warnings about odd-but-usable input go to stderr, prefixed "odd:".
Damaged input stops the program with exit status 1 and prefix "error:".
"""
import sys
from collections import Counter

from Bio.Data import CodonTable

SUPPORTED_TABLES = (1, 2, 11)
# Characters allowed in a sequence line: the four bases plus IUPAC ambiguity codes.
ALLOWED_SEQ_CHARS = set("ACGTRYSWKMBDHVN")
UNAMBIGUOUS = set("ACGT")
ALL_CODONS = sorted(a + b + c for a in "ACGT" for b in "ACGT" for c in "ACGT")


class Damaged(Exception):
    """The input file is damaged; the program must stop."""


class Usage(Exception):
    """Bad command-line arguments or unreadable file."""


def warn(msg):
    print(f"odd: {msg}", file=sys.stderr)


def read_records(path):
    """Parse a FASTA file strictly. Returns a list of (header, sequence, lineno)."""
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        raise Usage(f"cannot read {path}: {exc.strerror}")

    if b"\x00" in raw:
        raise Damaged("file contains NUL bytes; it is binary, not FASTA")
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        raise Damaged("file contains non-ASCII bytes; it is not plain FASTA text")
    if "\r" in text:
        warn("file has carriage returns (Windows line endings); they were ignored")
        text = text.replace("\r", "")

    records = []  # each: [header, list_of_sequence_lines, lineno]
    for lineno, line in enumerate(text.split("\n"), 1):
        line = line.strip()
        if not line:
            continue
        if line.startswith(">"):
            header = line[1:].strip()
            if not header:
                raise Damaged(f"line {lineno}: FASTA header has no name")
            records.append([header, [], lineno])
        else:
            if not records:
                raise Damaged(f"line {lineno}: sequence data before the first '>' header")
            records[-1][1].append((lineno, line))

    if not records:
        raise Damaged("no FASTA records found (empty file or no '>' header)")

    result = []
    for header, seq_lines, hdr_line in records:
        if not seq_lines:
            raise Damaged(f"line {hdr_line}: record '{header}' has no sequence")
        seq_parts = []
        for lineno, line in seq_lines:
            bad = sorted(set(line.upper()) - ALLOWED_SEQ_CHARS)
            if bad:
                raise Damaged(
                    f"line {lineno}: record '{header}' has invalid character(s) "
                    f"{' '.join(repr(c) for c in bad)}"
                )
            if any(c.islower() for c in line):
                warn(f"record '{header}' has lowercase bases (line {lineno}); treated as upper case")
            seq_parts.append(line.upper())
        result.append((header, "".join(seq_parts), hdr_line))
    return result


def analyse(records, table):
    """Count codons over all records. Returns (counts, ambiguous_skipped)."""
    stops = table.stop_codons
    starts = table.start_codons
    counts = Counter()
    ambiguous = 0
    seen_ids = Counter(h.split()[0] for h, _, _ in records)
    for name, count in seen_ids.items():
        if count > 1:
            warn(f"sequence name '{name}' appears {count} times")

    for header, seq, _ in records:
        name = header.split()[0]
        n_codons = len(seq) // 3
        if len(seq) % 3:
            warn(f"record '{name}' length {len(seq)} is not a multiple of 3; "
                 f"last {len(seq) % 3} base(s) ignored")
        if n_codons == 0:
            raise Damaged(f"record '{name}' is shorter than one codon")

        codons = [seq[3 * i:3 * i + 3] for i in range(n_codons)]
        if codons[0] not in starts:
            warn(f"record '{name}' does not start with a start codon for this table (starts with {codons[0]})")
        if codons[-1] not in stops:
            warn(f"record '{name}' does not end with a stop codon (ends with {codons[-1]})")

        for i, codon in enumerate(codons):
            if not set(codon) <= UNAMBIGUOUS:
                ambiguous += 1
                continue
            if codon in stops and i != n_codons - 1:
                warn(f"record '{name}' has an internal stop codon {codon} at codon {i + 1}")
            counts[codon] += 1
    return counts, ambiguous


def main(argv):
    if len(argv) != 3:
        raise Usage("usage: ./run GENES.fasta TABLE   (TABLE is 1, 2 or 11)")
    path, table_arg = argv[1], argv[2]
    try:
        table_id = int(table_arg)
    except ValueError:
        raise Usage(f"genetic code must be 1, 2 or 11, not {table_arg!r}")
    if table_id not in SUPPORTED_TABLES:
        raise Usage(f"genetic code must be 1, 2 or 11, not {table_arg!r}")
    table = CodonTable.unambiguous_dna_by_id[table_id]

    records = read_records(path)
    counts, ambiguous = analyse(records, table)
    if ambiguous:
        warn(f"{ambiguous} codon(s) containing ambiguity codes (e.g. N) were skipped")

    def amino_of(codon):
        return "*" if codon in table.stop_codons else table.forward_table[codon]

    totals = Counter()
    for codon in ALL_CODONS:
        totals[amino_of(codon)] += counts[codon]

    out = ["codon\tamino\tcount\tfraction"]
    for codon in ALL_CODONS:
        aa = amino_of(codon)
        total = totals[aa]
        frac = f"{counts[codon] / total:.4f}" if total else "NA"
        out.append(f"{codon}\t{aa}\t{counts[codon]}\t{frac}")
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except Damaged as exc:
        print(f"error: damaged input: {exc}. Stopping.", file=sys.stderr)
        sys.exit(1)
    except Usage as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
