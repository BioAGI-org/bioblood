"""Codon usage per amino acid for a FASTA file of genes.

Usage:  ./run genes.fasta TABLE      (TABLE is 1, 2 or 11; NCBI genetic code)

Writes a tab-separated table to stdout with one row per codon (all 64, sorted):
    codon  amino  count  fraction
where fraction is this codon's share of all codons for the same amino acid
(NA when that amino acid never occurs). Notes about unusual but valid input go
to stderr. Damaged input stops with a message on stderr and exit status 1.
"""

import re
import sys
from collections import Counter
from itertools import product

from Bio.Data import CodonTable

EXIT_DAMAGED = 1
EXIT_USAGE = 2

SUPPORTED_TABLES = ("1", "2", "11")

# IUPAC nucleotide letters (upper case). Anything else inside a sequence line
# is treated as damage, except '-' and '*', which are unusual but valid.
IUPAC_NUCLEOTIDES = set("ACGTUNRYKMSWBDHV")
UNUSUAL_SYMBOLS = set("-*")
UNIVERSAL_BASES = set("ACGT")

CODONS = ["".join(p) for p in product("ACGT", repeat=3)]


class Damaged(Exception):
    """Raised when the input file is damaged; the program stops."""


class Note:
    """Collects notes about unusual but valid input, reported on stderr."""

    def __init__(self):
        self.lines = []

    def add(self, message):
        self.lines.append(message)

    def flush(self, err=sys.stderr):
        for line in self.lines:
            print("note: " + line, file=err)


def genetic_code(table_id):
    """Return a dict codon -> one-letter amino acid ('*' for stop) for an NCBI table."""
    table = CodonTable.unambiguous_dna_by_id[int(table_id)]
    code = {}
    for codon in CODONS:
        if codon in table.stop_codons:
            code[codon] = "*"
        else:
            code[codon] = table.forward_table[codon]
    return code


def parse_fasta(text, note):
    """Parse FASTA text into a list of (name, sequence) pairs.

    Raises Damaged if the text is not FASTA we can trust.
    """
    if "\x00" in text:
        raise Damaged("file contains NUL bytes; it is binary or corrupted")

    records = []
    current = None  # [name, [sequence fragments]]
    seen_names = Counter()

    for line_no, raw in enumerate(text.split("\n"), start=1):
        line = raw.rstrip("\r")
        if line.strip() == "":
            continue
        if line.startswith(";"):
            note.add(f"line {line_no}: old-style ';' comment skipped")
            continue
        if line.startswith(">"):
            name = line[1:].strip()
            if name == "":
                note.add(f"line {line_no}: header with no name")
            if current is not None:
                records.append(current)
            current = [name, [], line_no]
            seen_names[name] += 1
            continue
        if current is None:
            raise Damaged(
                f"line {line_no}: sequence data before the first '>' header"
            )
        stripped = line.strip()
        if any(ch.isspace() for ch in stripped):
            raise Damaged(f"line {line_no}: spaces or tabs inside sequence data")
        for ch in stripped:
            if ch.upper() not in IUPAC_NUCLEOTIDES | UNUSUAL_SYMBOLS:
                raise Damaged(
                    f"line {line_no}: character {ch!r} is not a nucleotide code"
                )
        current[1].append(stripped)

    if current is not None:
        records.append(current)

    if not records:
        raise Damaged("no FASTA records found (empty file or no '>' header)")

    for name, count in seen_names.items():
        if count > 1:
            note.add(f"record name {name!r} appears {count} times")

    result = []
    for name, fragments, line_no in records:
        seq = "".join(fragments)
        if seq == "":
            note.add(f"record {name!r} (line {line_no}) has no sequence")
        result.append((name, seq))
    return result


def count_codons(records, note):
    """Count in-frame codons (frame 1 of each record) that are plain ACGT."""
    counts = Counter()
    skipped_ambiguous = 0
    trailing_bases = 0
    lowercase_records = 0
    rna_records = 0

    for name, seq in records:
        if seq != seq.upper():
            lowercase_records += 1
        upper = seq.upper()
        if "U" in upper:
            rna_records += 1
            upper = upper.replace("U", "T")
        remainder = len(upper) % 3
        if remainder:
            trailing_bases += remainder
            note.add(
                f"record {name!r}: length {len(upper)} is not a multiple of 3; "
                f"last {remainder} base(s) ignored"
            )
        for i in range(0, len(upper) - len(upper) % 3, 3):
            codon = upper[i : i + 3]
            if set(codon) <= UNIVERSAL_BASES:
                counts[codon] += 1
            else:
                skipped_ambiguous += 1

    if lowercase_records:
        note.add(f"{lowercase_records} record(s) in lower case; treated as upper case")
    if rna_records:
        note.add(f"{rna_records} record(s) contain U; treated as T")
    if skipped_ambiguous:
        note.add(
            f"{skipped_ambiguous} codon(s) containing N, other ambiguity codes, "
            "'-' or '*' were not counted"
        )
    return counts


def internal_stops(records, code):
    """Count stop codons before the final codon of each record (unusual)."""
    total = 0
    for name, seq in records:
        upper = seq.upper().replace("U", "T")
        codons = [upper[i : i + 3] for i in range(0, len(upper) - len(upper) % 3, 3)]
        for codon in codons[:-1]:
            if set(codon) <= UNIVERSAL_BASES and code[codon] == "*":
                total += 1
    return total


def usage_table(counts, code):
    """Return rows (codon, amino, count, fraction_text) for all 64 codons."""
    totals = Counter()
    for codon in CODONS:
        totals[code[codon]] += counts.get(codon, 0)

    rows = []
    for codon in CODONS:
        amino = code[codon]
        count = counts.get(codon, 0)
        total = totals[amino]
        fraction = "NA" if total == 0 else f"{count / total:.4f}"
        rows.append((codon, amino, count, fraction))
    return rows


def run(path, table_id, out=sys.stdout, err=sys.stderr):
    """Run the analysis; return the exit status."""
    note = Note()
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise Damaged("file is not valid UTF-8 text")

        records = parse_fasta(text, note)
        code = genetic_code(table_id)
        counts = count_codons(records, note)

        if sum(counts.values()) == 0:
            note.add("no complete ACGT codons were found; all counts are zero")

        stops = internal_stops(records, code)
        if stops:
            note.add(f"{stops} internal stop codon(s) found (counted as usual)")

        note.add(f"{len(records)} record(s), {sum(counts.values())} codon(s) counted, "
                 f"genetic code {table_id}")
    except Damaged as problem:
        note.flush(err)
        print(f"error: {path} looks damaged: {problem}. Stopping.", file=err)
        return EXIT_DAMAGED
    except OSError as problem:
        print(f"error: cannot read {path}: {problem.strerror}", file=err)
        return EXIT_DAMAGED

    note.flush(err)
    out.write("codon\tamino\tcount\tfraction\n")
    for codon, amino, count, fraction in usage_table(counts, code):
        out.write(f"{codon}\t{amino}\t{count}\t{fraction}\n")
    return 0


def main(argv):
    if len(argv) != 2 or argv[1] not in SUPPORTED_TABLES:
        print(
            "usage: ./run genes.fasta TABLE\n"
            "  TABLE is the NCBI genetic code: 1 (standard), 2 (vertebrate "
            "mitochondrial) or 11 (bacterial/archaeal/plant plastid)",
            file=sys.stderr,
        )
        return EXIT_USAGE
    return run(argv[0], argv[1])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
