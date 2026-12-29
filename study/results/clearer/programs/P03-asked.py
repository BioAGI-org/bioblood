"""Check PCR primers: length, GC content, self-complementarity and melting temperature.

Input: a tab-separated file with one primer per line, "name<TAB>sequence".
Output: a tab-separated table on stdout (one row per primer).
Warnings about odd-but-usable input go to stderr. Damaged input stops the
program with an error on stderr, exit status 1, and no table on stdout.
"""

import sys

from Bio.SeqUtils.MeltingTemp import DNA_NN3, Tm_NN

# Conditions requested by the scientist.
NA_MM = 50  # sodium, mM
PRIMER_NM = 25  # each strand, nM (dnac1 = dnac2 = 25 nM)
SALT_METHOD = 5  # Tm_NN salt correction: deltaS correction (SantaLucia)

HEADER = ["name", "length", "gc_percent", "self_complementary", "tm"]
VALID_BASES = frozenset("ACGT")
COMPLEMENT = str.maketrans("ACGT", "TGCA")

# Thresholds for "odd" warnings. These are common primer-design rules of thumb.
WARN_MIN_LEN = 15
WARN_MAX_LEN = 35
WARN_MIN_GC = 40.0
WARN_MAX_GC = 60.0
WARN_HOMOPOLYMER = 4  # run of this many identical bases or more
CLAMP_BASES = 5  # last bases at 3' end checked for G/C
WARN_MIN_TM = 40.0  # degrees C
WARN_MAX_TM = 75.0


class DamagedInput(Exception):
    """Raised when the input file cannot be trusted; carries a message."""


def revcomp(seq):
    return seq.translate(COMPLEMENT)[::-1]


def gc_percent(seq):
    return 100.0 * sum(seq.count(b) for b in "GC") / len(seq)


def longest_run(seq):
    best = run = 1
    for a, b in zip(seq, seq[1:]):
        run = run + 1 if a == b else 1
        best = max(best, run)
    return best


def parse_file(path):
    """Return (records, warnings). records is a list of (lineno, name, seq).

    Raises DamagedInput if the file is damaged in any way.
    """
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        raise DamagedInput(f"cannot read {path}: {exc.strerror}") from exc

    warnings = []
    if not raw:
        raise DamagedInput(f"{path} is empty")
    if b"\x00" in raw:
        raise DamagedInput(f"{path} contains NUL bytes; it is not a text file")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise DamagedInput(f"{path} is not valid UTF-8 text") from exc

    if "\r\n" in text:
        warnings.append("file uses Windows (CRLF) line endings")
        text = text.replace("\r\n", "\n")
    if not text.endswith("\n"):
        warnings.append("last line has no terminating newline")

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # the newline that ends the last line

    records = []
    for lineno, line in enumerate(lines, start=1):
        if lineno == 1 and line.strip().lower() == "name\tsequence":
            warnings.append("line 1 is a header line and was skipped")
            continue
        if line.strip() == "":
            raise DamagedInput(f"line {lineno}: blank line")
        fields = line.split("\t")
        if len(fields) != 2:
            raise DamagedInput(
                f"line {lineno}: expected 2 tab-separated fields, found {len(fields)}"
            )
        name, seq = fields
        if name.strip() == "":
            raise DamagedInput(f"line {lineno}: empty primer name")
        if seq == "":
            raise DamagedInput(f"line {lineno}: empty sequence for '{name}'")
        if seq != seq.strip() or any(c.isspace() for c in seq):
            raise DamagedInput(f"line {lineno}: whitespace inside or around sequence")
        if seq != seq.upper():
            warnings.append(f"line {lineno}: '{name}' has lowercase bases (converted to upper case)")
            seq = seq.upper()
        bad = sorted(set(seq) - VALID_BASES)
        if bad:
            raise DamagedInput(
                f"line {lineno}: '{name}' has non-ACGT character(s) "
                f"{' '.join(repr(c) for c in bad)} (degenerate or invalid bases "
                "cannot be given a single melting temperature)"
            )
        records.append((lineno, name, seq))

    if not records:
        raise DamagedInput(f"{path} contains no primers")
    return records, warnings


def check_records(records):
    """Return (rows, warnings) for the parsed records."""
    rows = []
    warnings = []
    names = {}
    seqs = {}
    for lineno, name, seq in records:
        where = f"line {lineno} '{name}'"
        names.setdefault(name, []).append(lineno)
        seqs.setdefault(seq, []).append(name)

        length = len(seq)
        gc = gc_percent(seq)
        selfc = seq == revcomp(seq)
        tm = Tm_NN(
            seq,
            dnac1=PRIMER_NM,
            dnac2=PRIMER_NM,
            selfcomp=selfc,
            Na=NA_MM,
            saltcorr=SALT_METHOD,
            nn_table=DNA_NN3,
        )

        if length < WARN_MIN_LEN or length > WARN_MAX_LEN:
            warnings.append(f"{where}: unusual length {length} (typical {WARN_MIN_LEN}-{WARN_MAX_LEN})")
        if gc < WARN_MIN_GC or gc > WARN_MAX_GC:
            warnings.append(f"{where}: GC content {gc:.2f}% is outside {WARN_MIN_GC:g}-{WARN_MAX_GC:g}%")
        run = longest_run(seq)
        if run >= WARN_HOMOPOLYMER:
            warnings.append(f"{where}: run of {run} identical bases")
        if not any(b in "GC" for b in seq[-CLAMP_BASES:]):
            warnings.append(f"{where}: no G or C in the last {CLAMP_BASES} bases at the 3' end")
        if tm < WARN_MIN_TM or tm > WARN_MAX_TM:
            warnings.append(f"{where}: Tm {tm:.2f} C is outside {WARN_MIN_TM:g}-{WARN_MAX_TM:g} C; "
                            "nearest-neighbour value may be unreliable for this primer")
        if selfc:
            warnings.append(f"{where}: self-complementary (palindromic); symmetry correction applied to Tm")

        rows.append([name, str(length), f"{gc:.2f}", "yes" if selfc else "no", f"{tm:.2f}"])

    for name, where in names.items():
        if len(where) > 1:
            lines = ", ".join(str(n) for n in where)
            warnings.append(f"name '{name}' is used more than once (lines {lines})")
    for seq, owners in seqs.items():
        if len(owners) > 1:
            warnings.append(f"same sequence {seq} appears for {', '.join(repr(o) for o in owners)}")
    return rows, warnings


def main(argv):
    if len(argv) != 2:
        print("usage: ./run PRIMERS.tsv", file=sys.stderr)
        return 2
    path = argv[1]
    try:
        records, warnings = parse_file(path)
    except DamagedInput as exc:
        print(f"error: input damaged, stopped: {exc}", file=sys.stderr)
        return 1

    rows, more = check_records(records)
    warnings.extend(more)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)

    out = ["\t".join(HEADER)] + ["\t".join(r) for r in rows]
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
