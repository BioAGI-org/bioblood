"""Protein property calculator.

For each protein in a FASTA file, print a tab-separated table with:
  id, length, weight (average mass, Da), gravy (Kyte-Doolittle),
  aromaticity (F+W+Y fraction), extinction (M^-1 cm^-1 at 280 nm,
  assuming cysteines form disulfides).

If the file is damaged, nothing is printed on stdout and the program exits 1.
Unusual but valid input produces a warning on stderr and the run continues.
"""

import sys

try:
    # biop-ai provides the Bio package; it holds the standard average residue masses.
    from Bio.Data.IUPACData import protein_weights as FREE_AA_MASS
except ImportError:  # pragma: no cover - fallback if Bio is unavailable
    FREE_AA_MASS = {
        "A": 89.0932, "C": 121.1582, "D": 133.1027, "E": 147.1293, "F": 165.1891,
        "G": 75.0666, "H": 155.1546, "I": 131.1729, "K": 146.1876, "L": 131.1729,
        "M": 149.2113, "N": 132.1179, "O": 255.3134, "P": 115.1305, "Q": 146.1445,
        "R": 174.201, "S": 105.0926, "T": 119.1192, "U": 168.0532, "V": 117.1463,
        "W": 204.2252, "Y": 181.1885,
    }

WATER_MASS = 18.0153  # Da, removed once per peptide bond (as Biopython does)

# Kyte-Doolittle hydropathy values for the 20 standard amino acids.
KYTE_DOOLITTLE = {
    "A": 1.8, "R": -4.5, "N": -3.5, "D": -3.5, "C": 2.5,
    "Q": -3.5, "E": -3.5, "G": -0.4, "H": -3.2, "I": 4.5,
    "L": 3.8, "K": -3.9, "M": 1.9, "F": 2.8, "P": -1.6,
    "S": -0.8, "T": -0.7, "W": -0.9, "Y": -1.3, "V": 4.2,
}

# Residues with a known mass but no hydropathy/aromaticity class (U, O) and
# ambiguous codes (X, B, Z, J) are handled explicitly below.
AMBIGUOUS = set("XBZJ")
EXTINCTION = {"W": 5500, "Y": 1490, "C_PAIR": 125}


class DamagedFile(Exception):
    """Raised when the input is damaged. Carries a line number and message."""

    def __init__(self, line_no, message):
        super().__init__(message)
        self.line_no = line_no
        self.message = message


def parse_fasta(data_bytes, warnings):
    """Parse and validate the whole file. Returns a list of records.

    Each record is a dict with keys: id, header_line, seq (uppercase, no trailing stop),
    and seq_line (line number of the header). Raises DamagedFile on any damage.
    """
    try:
        text = data_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise DamagedFile(None, f"file is not valid UTF-8 text ({exc})")

    if text.startswith("\ufeff"):
        warnings.append("file starts with a byte-order mark; it was ignored")
        text = text[1:]

    lines = text.splitlines()
    records = []
    current = None
    seen_ids = {}

    def finish(rec):
        if rec is None:
            return
        if not rec["chunks"]:
            raise DamagedFile(rec["header_line"], f"record '{rec['id']}' has no sequence")
        seq = "".join(rec["chunks"])
        # A single trailing '*' is a normal stop-codon marker; strip it.
        if seq.endswith("*"):
            seq = seq[:-1]
            rec["stop_stripped"] = True
        # Any other '*' is not a residue; it is dropped (and reported later).
        rec["internal_stop"] = "*" in seq
        seq = seq.replace("*", "")
        if not seq:
            raise DamagedFile(rec["header_line"], f"record '{rec['id']}' has no residues")
        rec["seq"] = seq
        del rec["chunks"]
        records.append(rec)

    for line_no, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line:
            continue  # blank lines are tolerated
        if line.startswith(">"):
            finish(current)
            header = line[1:].strip()
            if not header:
                raise DamagedFile(line_no, "header line has no identifier")
            rec_id = header.split()[0]
            if rec_id in seen_ids:
                warnings.append(
                    f"line {line_no}: identifier '{rec_id}' is used more than once "
                    f"(first at line {seen_ids[rec_id]}); both are reported"
                )
            else:
                seen_ids[rec_id] = line_no
            current = {"id": rec_id, "header_line": line_no, "chunks": []}
            continue

        if current is None:
            raise DamagedFile(line_no, "sequence data appears before any '>' header")

        # Sequence line: letters only, plus '*' (stop marker).
        for ch in line:
            if not (ch.isascii() and (ch.isalpha() or ch == "*")):
                raise DamagedFile(
                    line_no,
                    f"invalid character {ch!r} in sequence of record '{current['id']}'",
                )
        if any(ch.isspace() for ch in line):
            raise DamagedFile(line_no, f"whitespace inside sequence of record '{current['id']}'")
        current["chunks"].append(line.upper())

    finish(current)

    if not records:
        raise DamagedFile(None, "no protein records found")

    # Unusual-but-valid content notes.
    for rec in records:
        seq = rec["seq"]
        if rec.get("stop_stripped"):
            warnings.append(f"record '{rec['id']}': trailing '*' stop marker removed")
        if rec.get("internal_stop"):
            warnings.append(
                f"record '{rec['id']}': internal '*' (stop) inside sequence; it is ignored in all calculations"
            )
        ambiguous = sorted(set(seq) & AMBIGUOUS)
        if ambiguous:
            warnings.append(
                f"record '{rec['id']}': ambiguous residue code(s) {', '.join(ambiguous)} "
                f"ignored in weight, gravy and aromaticity"
            )
        if "U" in seq or "O" in seq:
            warnings.append(
                f"record '{rec['id']}': selenocysteine (U) / pyrrolysine (O) present; "
                f"counted in weight, ignored in gravy and aromaticity"
            )
    return records


def compute(seq, warnings, rec_id):
    """Return (length, weight, gravy, aromaticity, extinction) for one sequence."""
    length = len(seq)

    # Weight: sum of free average amino-acid masses minus water per peptide bond.
    # Ambiguous codes and internal stops have no defined mass here and are skipped.
    counted = [aa for aa in seq if aa in FREE_AA_MASS and aa not in AMBIGUOUS]
    if counted:
        weight = sum(FREE_AA_MASS[aa] for aa in counted) - (len(counted) - 1) * WATER_MASS
    else:
        weight = None

    # Gravy and aromaticity use the 20 standard residues only.
    standard = [aa for aa in seq if aa in KYTE_DOOLITTLE]
    if standard:
        gravy = sum(KYTE_DOOLITTLE[aa] for aa in standard) / len(standard)
        aromatic = sum(1 for aa in standard if aa in "FWY")
        aromaticity = aromatic / len(standard)
    else:
        gravy = aromaticity = None

    # Extinction at 280 nm: Trp and Tyr, plus one disulfide (125) per pair of Cys.
    n_w = seq.count("W")
    n_y = seq.count("Y")
    n_c = seq.count("C")
    if n_c % 2:
        warnings.append(
            f"record '{rec_id}': odd number of cysteines ({n_c}); one is unpaired and not counted in extinction"
        )
    extinction = EXTINCTION["W"] * n_w + EXTINCTION["Y"] * n_y + EXTINCTION["C_PAIR"] * (n_c // 2)

    return length, weight, gravy, aromaticity, extinction


def fmt(value, spec):
    return "NA" if value is None else format(value, spec)


def main(argv):
    if len(argv) != 2:
        print("usage: ./run FILE.fasta", file=sys.stderr)
        return 2
    path = argv[1]
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        print(f"error: cannot read {path}: {exc.strerror}", file=sys.stderr)
        return 1

    warnings = []
    if not data.strip():
        print(f"error: {path} is empty; stopping", file=sys.stderr)
        return 1

    try:
        records = parse_fasta(data, warnings)
    except DamagedFile as exc:
        where = f"line {exc.line_no}: " if exc.line_no else ""
        print(f"error: {path} is damaged ({where}{exc.message}); stopping, no results written",
              file=sys.stderr)
        return 1

    rows = []
    for rec in records:
        length, weight, gravy, aromaticity, extinction = compute(rec["seq"], warnings, rec["id"])
        rows.append(
            "\t".join([
                rec["id"],
                str(length),
                fmt(weight, ".2f"),
                fmt(gravy, ".4f"),
                fmt(aromaticity, ".4f"),
                str(extinction),
            ])
        )

    print("id\tlength\tweight\tgravy\taromaticity\textinction")
    for row in rows:
        print(row)

    for msg in warnings:
        print(f"note: {msg}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
