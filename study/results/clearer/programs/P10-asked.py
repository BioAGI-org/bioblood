#!/usr/bin/env python3
"""Cut DNA sequences from a FASTA file with a restriction enzyme and report fragment sizes.

Usage:
    ./run FASTA SITE OFFSET linear|circular

SITE    recognition sequence, IUPAC DNA letters allowed (e.g. GAATTC, GANTC).
OFFSET  integer: the cut falls OFFSET bases into the site on the strand it is read on
        (EcoRI G^AATTC is OFFSET 1). Negative or larger-than-site values are allowed,
        for enzymes that cut outside their site.
linear | circular   topology of every record in the file.

Output: one line per record, tab-separated, with a header:
    id  sites  cuts  fragments
Cut positions are 0-based: a cut at p lies just before base p of the top strand.
Fragments are listed largest first.

Warnings about anything unusual go to stderr. If the file is damaged or the
arguments are wrong, nothing is printed to stdout and the exit status is 2.
"""
import re
import sys

from Bio.Seq import Seq

# Site letters -> regex character class for matching sequence bases.
SITE_CLASS = {
    "A": "A", "C": "C", "G": "G", "T": "T",
    "R": "[AG]", "Y": "[CT]", "S": "[CG]", "W": "[AT]", "K": "[GT]", "M": "[AC]",
    "B": "[CGT]", "D": "[AGT]", "H": "[ACT]", "V": "[ACG]", "N": "[ACGT]",
}
# Characters allowed in sequence lines (after upper-casing).
SEQ_ALLOWED = set("ACGTN") | set("RYSWKMBDHV")
AMBIGUOUS = set("NRYSWKMBDHV")


class Problem(Exception):
    """A usage error or a damaged input file. Stops the program with exit status 2."""


def parse_fasta(path):
    """Strictly parse a FASTA file. Returns a list of (id, sequence, lowercase_flag)."""
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        raise Problem(f"cannot read {path!r}: {exc.strerror}")
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        raise Problem(f"{path!r} is not plain ASCII text; it may be binary or corrupted")

    records = []  # each: {"id", "parts", "line", "lower"}
    current = None
    for lineno, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        if line.startswith(">"):
            name = line[1:].strip()
            if not name:
                raise Problem(f"line {lineno}: FASTA header has no identifier")
            current = {"id": name.split()[0], "parts": [], "line": lineno, "lower": False}
            records.append(current)
        else:
            if current is None:
                raise Problem(f"line {lineno}: sequence data before the first '>' header")
            if line != line.upper():
                current["lower"] = True
            upper = line.upper()
            bad = sorted(set(upper) - SEQ_ALLOWED)
            if bad:
                raise Problem(
                    f"line {lineno}: unexpected characters {''.join(bad)!r} in sequence "
                    f"(record {current['id']!r})"
                )
            current["parts"].append(upper)

    if not records:
        raise Problem("no FASTA records found")
    result = []
    for rec in records:
        seq = "".join(rec["parts"])
        if not seq:
            raise Problem(f"record {rec['id']!r} (line {rec['line']}) has no sequence")
        result.append((rec["id"], seq, rec["lower"]))
    return result


def site_regex(site):
    return "".join(SITE_CLASS[c] for c in site)


def find_starts(seq, site, circular):
    """0-based start positions of every match of `site` on `seq` (overlaps included).

    For circular molecules the sequence is searched across the origin, and each match
    is reported once, at its start position in [0, len(seq)).
    """
    n, k = len(seq), len(site)
    pattern = f"(?=({site_regex(site)}))"
    if circular:
        search = seq + seq[: k - 1]
        return [m.start() for m in re.finditer(pattern, search) if m.start() < n]
    return [m.start() for m in re.finditer(pattern, seq)]


def digest(seq, site, offset, circular, warnings):
    """Return (site_count, sorted_cuts, fragments_largest_first)."""
    n, k = len(seq), len(site)
    if circular and k > n:
        return 0, [], [n]

    # Forward strand: cut at start + offset.
    forward = find_starts(seq, site, circular)
    hits = [s + offset for s in forward]
    site_count = len(forward)

    # Non-palindromic sites are also recognised on the opposite strand. On that strand
    # the site reads as its reverse complement; the cut is then k - offset bases into
    # the forward match. Palindromic sites are only read once (forward), which is the
    # convention used in the example.
    rc = str(Seq(site).reverse_complement())
    if rc != site:
        reverse = find_starts(seq, rc, circular)
        hits += [s + (k - offset) for s in reverse]
        site_count += len(reverse)

    if circular:
        cuts = sorted({c % n for c in hits})
        if not cuts:
            return site_count, [], [n]
        frags = [b - a for a, b in zip(cuts, cuts[1:])] + [cuts[0] + n - cuts[-1]]
    else:
        cuts = []
        for c in sorted(set(hits)):
            if 0 < c < n:
                cuts.append(c)
            else:
                warnings.append(
                    f"cut at position {c} is outside or at the end of the molecule "
                    f"(length {n}); it makes no fragment and is ignored"
                )
        points = [0] + cuts + [n]
        frags = [b - a for a, b in zip(points, points[1:])]

    zero = [f for f in frags if f == 0]
    if zero:
        warnings.append(f"{len(zero)} zero-length fragment(s) dropped")
    frags = [f for f in frags if f > 0]
    return site_count, cuts, sorted(frags, reverse=True)


def check_site(site):
    if not site:
        raise Problem("the recognition SITE is empty")
    bad = sorted(set(site) - set(SITE_CLASS))
    if bad:
        raise Problem(f"SITE {site!r} has characters that are not IUPAC DNA letters: {''.join(bad)!r}")


def main(argv):
    if len(argv) != 5:
        raise Problem("usage: ./run FASTA SITE OFFSET linear|circular")
    path, site, offset_text, topology = argv[1:]
    site = site.upper()
    check_site(site)
    try:
        offset = int(offset_text)
    except ValueError:
        raise Problem(f"OFFSET must be an integer, got {offset_text!r}")
    if topology not in ("linear", "circular"):
        raise Problem(f"topology must be 'linear' or 'circular', got {topology!r}")
    circular = topology == "circular"

    records = parse_fasta(path)  # raises Problem before anything is printed

    warnings = []
    seen = set()
    rc = str(Seq(site).reverse_complement())
    if rc != site:
        warnings.append(
            f"site {site} is not palindromic; matches on the opposite strand are counted "
            f"too, with the cut placed at {len(site)} - OFFSET bases into the match"
        )
    if not 0 <= offset <= len(site):
        warnings.append(f"OFFSET {offset} lies outside the site (length {len(site)}); cuts fall outside the recognition sequence")

    rows = []
    for rec_id, seq, lower in records:
        local = []
        if rec_id in seen:
            local.append("duplicate record identifier")
        seen.add(rec_id)
        if lower:
            local.append("contains lowercase bases (treated as uppercase)")
        amb = sorted(set(seq) & AMBIGUOUS)
        if amb:
            local.append(
                f"contains ambiguity/unknown bases {''.join(amb)} "
                f"({sum(seq.count(c) for c in amb)} total); sites overlapping them may be missed or miscounted"
            )
        if len(seq) < len(site):
            local.append(f"sequence ({len(seq)} bp) is shorter than the site")

        local_warnings = []
        count, cuts, frags = digest(seq, site, offset, circular, local_warnings)
        local += local_warnings
        if count == 0:
            local.append("no sites found")
        for w in local:
            warnings.append(f"{rec_id}: {w}")
        rows.append((rec_id, count, cuts, frags))

    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)

    print("id\tsites\tcuts\tfragments")
    for rec_id, count, cuts, frags in rows:
        cut_text = ",".join(str(c) for c in cuts) if cuts else "-"
        frag_text = ",".join(str(f) for f in frags)
        print(f"{rec_id}\t{count}\t{cut_text}\t{frag_text}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except Problem as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
