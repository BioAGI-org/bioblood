"""Check PCR primers listed in a two-column TSV file (name<TAB>sequence).

For each primer, print: name, length, GC percent, self-complementary (yes/no)
and melting temperature (nearest-neighbour, Allawi & SantaLucia 1997,
50 mM Na+, 25 nM of each strand, self-complementary correction).

Results go to stdout as TSV. Notes about unusual but valid input go to stderr.
If the file is damaged, nothing is written to stdout and the program exits 1.
"""

import sys

from Bio.SeqUtils import MeltingTemp as mt

HEADER = ["name", "length", "gc_percent", "self_complementary", "tm"]

# Nucleotide letters accepted in a sequence after upper-casing.
# ACGT are the standard bases, U is RNA (converted to T), and the rest are
# IUPAC degeneracy codes (N = any base, R = A/G, ...), which are common in
# degenerate PCR primers.
ALLOWED = set("ACGTUNRYKMSWBDHV")

# Complement map for the self-complementarity check (IUPAC-aware).
COMPLEMENT = str.maketrans(
    "ACGTNRYKMSWBDHV",
    "TGCANYRMKSWVHDB",
)

STANDARD = set("ACGT")

NA = "NA"


class DamagedFileError(Exception):
    pass


def note(message):
    print(f"note: {message}", file=sys.stderr)


def reverse_complement(seq):
    return seq.translate(COMPLEMENT)[::-1]


def parse_primers(path):
    """Return a list of (name, sequence) tuples. Raise DamagedFileError if damaged."""
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        raise DamagedFileError(f"cannot read {path}: {exc.strerror}") from exc

    if b"\x00" in raw:
        raise DamagedFileError(f"{path} contains NUL bytes; it looks like a binary file")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise DamagedFileError(f"{path} is not valid UTF-8 text") from exc

    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # file ends with a newline (or is empty)

    primers = []
    seen_names = {}
    crlf_seen = False
    for lineno, line in enumerate(lines, start=1):
        if line.endswith("\r"):
            crlf_seen = True
            line = line[:-1]
        where = f"{path} line {lineno}"

        if line.strip() == "":
            note(f"{where}: blank line skipped")
            continue

        fields = line.split("\t")
        if lineno == 1 and [f.strip().lower() for f in fields] == ["name", "sequence"]:
            note(f"{where}: column header skipped")
            continue

        if len(fields) != 2:
            raise DamagedFileError(
                f"{where}: expected 2 tab-separated fields (name, sequence), "
                f"found {len(fields)}"
            )

        name = fields[0].strip()
        raw_seq = fields[1].strip()
        if not name:
            raise DamagedFileError(f"{where}: primer name is empty")
        if not raw_seq:
            raise DamagedFileError(f"{where}: sequence for '{name}' is empty")

        seq = raw_seq.upper()
        bad = sorted(set(seq) - ALLOWED)
        if bad:
            shown = " ".join(repr(c) for c in bad)
            raise DamagedFileError(
                f"{where}: sequence for '{name}' contains characters that are not "
                f"nucleotide codes: {shown}"
            )

        if raw_seq != seq:
            note(f"{where}: '{name}' has lower-case letters; converted to upper case")
        if "U" in seq:
            seq = seq.replace("U", "T")
            note(f"{where}: '{name}' contains U (RNA); treated as T (DNA)")
        if set(seq) - STANDARD:
            note(
                f"{where}: '{name}' has degenerate base codes "
                f"({''.join(sorted(set(seq) - STANDARD))}); Tm cannot be calculated, "
                f"reported as {NA}"
            )

        if name in seen_names:
            note(
                f"{where}: name '{name}' is already used on line {seen_names[name]}"
            )
        else:
            seen_names[name] = lineno

        primers.append((name, seq))

    if crlf_seen:
        note(f"{path} uses Windows (CRLF) line endings; handled")
    if not primers:
        note(f"{path} contains no primers; only the header is written")
    return primers


def analyse(name, seq):
    length = len(seq)
    gc = sum(1 for c in seq if c in "GC")
    gc_percent = 100.0 * gc / length
    self_comp = seq == reverse_complement(seq)

    if set(seq) <= STANDARD and length >= 2:
        tm = mt.Tm_NN(
            seq,
            nn_table=mt.DNA_NN3,  # Allawi & SantaLucia 1997
            dnac1=25,             # nM of each strand
            dnac2=25,             # nM of the complementary strand
            selfcomp=self_comp,   # self-complementary correction
            Na=50,                # mM sodium
            saltcorr=5,
        )
        tm_text = f"{tm:.2f}"
        if tm < 0:
            note(
                f"'{name}' has a calculated Tm below 0 C ({tm_text}); the "
                f"nearest-neighbour value is not meaningful for an oligo this short"
            )
    else:
        if length < 2 and set(seq) <= STANDARD:
            note(f"'{name}' is a single base; Tm cannot be calculated, reported as {NA}")
        tm_text = NA

    return [
        name,
        str(length),
        f"{gc_percent:.2f}",
        "yes" if self_comp else "no",
        tm_text,
    ]


def main(argv):
    if len(argv) != 2:
        print("usage: ./run PRIMERS.tsv", file=sys.stderr)
        return 2
    path = argv[1]
    try:
        primers = parse_primers(path)
    except DamagedFileError as exc:
        print(f"error: {exc}", file=sys.stderr)
        print("error: the file is damaged; stopped, no results written", file=sys.stderr)
        return 1

    rows = [HEADER] + [analyse(name, seq) for name, seq in primers]
    out = "\n".join("\t".join(row) for row in rows) + "\n"
    sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
