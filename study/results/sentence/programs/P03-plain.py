#!/usr/bin/env python3
"""Check PCR primers: length, GC content, self-complementarity and melting temperature.

Input: a tab-separated file with one primer per line, `name<TAB>sequence`.
A header line `name<TAB>sequence` is allowed and skipped. Blank lines and lines
starting with `#` are ignored. Any further columns are ignored.

Output: tab-separated table on stdout, one row per primer.

Melting temperature: nearest-neighbour method with the Allawi & SantaLucia (1997)
parameters (Biopython's DNA_NN3 table), 50 mM sodium, 25 nM of each strand,
Biopython's default salt correction (saltcorr=5), and the symmetry
correction for self-complementary primers.
"""

import argparse
import sys

from Bio.SeqUtils import MeltingTemp as mt

VALID_BASES = frozenset("ACGT")
COMPLEMENT = str.maketrans("ACGT", "TGCA")

NA_MM = 50.0  # sodium, mM
STRAND_NM = 25.0  # dnac1 and dnac2, nM each strand
SHORT_WARN_LENGTH = 8  # warn below this length

HEADER = ["name", "length", "gc_percent", "self_complementary", "tm"]


def reverse_complement(seq):
    return seq.translate(COMPLEMENT)[::-1]


def is_self_complementary(seq):
    """A primer is self-complementary if it equals its own reverse complement."""
    return seq == reverse_complement(seq)


def gc_percent(seq):
    gc = sum(1 for base in seq if base in "GC")
    return 100.0 * gc / len(seq)


def melting_temperature(seq, self_comp):
    return mt.Tm_NN(
        seq,
        nn_table=mt.DNA_NN3,  # Allawi & SantaLucia (1997)
        dnac1=STRAND_NM,
        dnac2=STRAND_NM,
        selfcomp=self_comp,
        Na=NA_MM,
        saltcorr=5,
    )


def split_line(line):
    """Return (name, sequence) or None if the line has no usable fields."""
    if "\t" in line:
        fields = line.split("\t")
    else:
        fields = line.split()
    fields = [f.strip() for f in fields]
    if len(fields) < 2:
        return None
    return fields[0], fields[1]


def read_primers(handle):
    """Parse primers. Returns (primers, errors); primers is a list of (name, seq)."""
    primers = []
    errors = []
    first_data_line = True
    for lineno, raw in enumerate(handle, start=1):
        line = raw.rstrip("\r\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parsed = split_line(line)
        if parsed is None:
            errors.append(f"line {lineno}: expected 'name<TAB>sequence', got {line!r}")
            first_data_line = False
            continue
        name, seq = parsed
        if first_data_line and name.lower() == "name" and seq.lower() in ("sequence", "seq"):
            first_data_line = False
            continue  # header row
        first_data_line = False

        seq_upper = seq.upper()
        bad = sorted(set(seq_upper) - VALID_BASES)
        if not seq_upper:
            errors.append(f"line {lineno} ({name}): empty sequence")
        elif bad:
            errors.append(
                f"line {lineno} ({name}): non-DNA characters {''.join(bad)!r} in sequence"
            )
        elif len(seq_upper) < 2:
            errors.append(f"line {lineno} ({name}): sequence too short (need at least 2 bases)")
        else:
            primers.append((name, seq_upper))
    return primers, errors


def format_row(name, seq):
    self_comp = is_self_complementary(seq)
    tm = melting_temperature(seq, self_comp)
    return [
        name,
        str(len(seq)),
        f"{gc_percent(seq):.2f}",
        "yes" if self_comp else "no",
        f"{tm:.2f}",
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("primers", help="TSV file of name<TAB>sequence, or '-' for stdin")
    args = parser.parse_args(argv)

    try:
        if args.primers == "-":
            primers, errors = read_primers(sys.stdin)
        else:
            with open(args.primers, encoding="utf-8") as handle:
                primers, errors = read_primers(handle)
    except OSError as exc:
        print(f"error: cannot read {args.primers}: {exc.strerror}", file=sys.stderr)
        return 1

    if errors:
        for message in errors:
            print(f"error: {message}", file=sys.stderr)
        print(f"error: {len(errors)} problem(s) found; no output written", file=sys.stderr)
        return 1
    if not primers:
        print("error: no primers found in input", file=sys.stderr)
        return 1

    out = sys.stdout
    out.write("\t".join(HEADER) + "\n")
    for name, seq in primers:
        if len(seq) < SHORT_WARN_LENGTH:
            print(
                f"warning: {name} is only {len(seq)} nt; nearest-neighbour Tm is "
                "not reliable for such short oligos",
                file=sys.stderr,
            )
        out.write("\t".join(format_row(name, seq)) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
