"""Check PCR primers: length, GC content, self-complementarity and Tm.

Input: a tab-separated file, one primer per line: NAME<TAB>SEQUENCE
Output (stdout): TSV with header name, length, gc_percent, self_complementary, tm
Warnings about odd-but-usable input go to stderr.
If the file is damaged, nothing is written to stdout and the program exits 1.
"""

import sys

from Bio.Seq import Seq
from Bio.SeqUtils import MeltingTemp as mt

VALID_BASES = set("ACGT")

# Conditions requested: Allawi & SantaLucia 1997 nearest-neighbour values
# (Biopython default DNA_NN3), 50 mM Na+, 25 nM of each strand.
TM_DNAC1 = 25  # nM, higher-concentration strand
TM_DNAC2 = 25  # nM, lower-concentration strand
TM_NA = 50  # mM

# Thresholds used only for "odd" warnings, not for rejecting input.
WARN_MIN_LEN = 15
WARN_MAX_LEN = 40
WARN_MIN_GC = 40.0
WARN_MAX_GC = 60.0


class DamagedFileError(Exception):
    """The input file cannot be trusted; processing stops."""


def parse_primers(data: bytes, warn):
    """Validate the raw file bytes and return a list of (name, sequence, line_no).

    Raises DamagedFileError on the first problem that makes the file unusable.
    Calls warn(message) for odd but usable input.
    """
    if b"\x00" in data:
        raise DamagedFileError("file contains NUL bytes; it is probably binary or corrupt")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise DamagedFileError(f"file is not valid UTF-8 text ({exc})") from exc

    if "\r" in text.replace("\r\n", ""):
        warn("file contains bare carriage returns (not CRLF line endings)")
    if "\r\n" in text:
        warn("file uses Windows (CRLF) line endings; they were ignored")
    text = text.replace("\r\n", "\n")

    if text.strip() == "":
        raise DamagedFileError("file is empty; no primers found")
    lines = text.split("\n")
    if text.endswith("\n"):
        lines.pop()  # the empty string after the final newline is not a line

    records = []
    seen_names = {}
    for line_no, line in enumerate(lines, start=1):
        if line.strip() == "":
            warn(f"line {line_no}: blank line skipped")
            continue

        fields = line.split("\t")
        if len(fields) != 2:
            raise DamagedFileError(
                f"line {line_no}: expected 2 tab-separated fields (name, sequence), "
                f"found {len(fields)}: {line!r}"
            )
        raw_name, raw_seq = fields

        name = raw_name.strip()
        if name == "":
            raise DamagedFileError(f"line {line_no}: primer name is empty")
        if name != raw_name:
            warn(f"line {line_no}: leading/trailing spaces removed from name {name!r}")

        seq = raw_seq.strip()
        if seq != raw_seq:
            warn(f"line {line_no}: leading/trailing spaces removed from sequence of {name!r}")
        if seq == "":
            raise DamagedFileError(f"line {line_no}: sequence for {name!r} is empty")

        upper = seq.upper()
        bad = sorted(set(upper) - VALID_BASES)
        if bad:
            shown = ", ".join(repr(c) for c in bad)
            raise DamagedFileError(
                f"line {line_no}: sequence for {name!r} has characters that are not A/C/G/T: "
                f"{shown} (ambiguity codes and U are not supported)"
            )
        if upper != seq:
            warn(f"line {line_no}: sequence for {name!r} is lower case; converted to upper case")

        if name in seen_names:
            warn(
                f"line {line_no}: name {name!r} is a duplicate of line {seen_names[name]}"
            )
        else:
            seen_names[name] = line_no

        records.append((name, upper, line_no))

    if not records:
        raise DamagedFileError("file contains no primer lines")
    return records


def analyse(name: str, seq: str, warn):
    """Return the result row for one primer and emit odd-value warnings."""
    length = len(seq)
    gc_count = sum(1 for base in seq if base in "GC")
    gc_percent = 100.0 * gc_count / length

    self_comp = seq == str(Seq(seq).reverse_complement())

    tm = mt.Tm_NN(
        seq,
        dnac1=TM_DNAC1,
        dnac2=TM_DNAC2,
        selfcomp=self_comp,
        Na=TM_NA,
    )

    if length < WARN_MIN_LEN:
        warn(f"{name}: short primer ({length} nt); Tm is less reliable")
    if length > WARN_MAX_LEN:
        warn(f"{name}: long primer ({length} nt)")
    if not (WARN_MIN_GC <= gc_percent <= WARN_MAX_GC):
        warn(f"{name}: GC content {gc_percent:.2f}% is outside {WARN_MIN_GC:g}-{WARN_MAX_GC:g}%")
    if self_comp:
        warn(f"{name}: sequence is self-complementary (palindromic); it can form a hairpin/dimer")

    return {
        "name": name,
        "length": length,
        "gc_percent": f"{gc_percent:.2f}",
        "self_complementary": "yes" if self_comp else "no",
        "tm": f"{tm:.2f}",
    }


def main(argv):
    if len(argv) != 2:
        print("usage: ./run PRIMERS.tsv", file=sys.stderr)
        return 2
    path = argv[1]

    def warn(message):
        print(f"warning: {message}", file=sys.stderr)

    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        print(f"error: cannot read {path}: {exc}", file=sys.stderr)
        return 1

    try:
        records = parse_primers(data, warn)
    except DamagedFileError as exc:
        print(f"error: {path} is damaged: {exc}. No results written.", file=sys.stderr)
        return 1

    rows = [analyse(name, seq, warn) for name, seq, _line_no in records]

    columns = ["name", "length", "gc_percent", "self_complementary", "tm"]
    out = sys.stdout
    out.write("\t".join(columns) + "\n")
    for row in rows:
        out.write("\t".join(str(row[c]) for c in columns) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
