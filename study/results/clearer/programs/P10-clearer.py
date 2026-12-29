#!/usr/bin/env python3
"""Digest DNA sequences from a FASTA file with a restriction enzyme site.

Usage: ./run FASTA SITE OFFSET linear|circular

For every record, prints one tab-separated line:
    id  sites  cuts  fragments
- sites:     number of recognition-site matches (both strands)
- cuts:      0-based cut coordinates (number of top-strand bases before the cut)
- fragments: fragment lengths, largest first

Damaged input stops the program with exit status 1 and no table.
Bad command-line arguments or an unreadable file give exit status 2.
Unusual but valid input is carried on with a "note:" line on stderr.
"""
import argparse
import re
import sys

# Standard IUPAC nucleotide codes -> the set of bases they stand for.
IUPAC_SETS = {
    "A": "A", "C": "C", "G": "G", "T": "T",
    "R": "AG", "Y": "CT", "S": "CG", "W": "AT", "K": "GT", "M": "AC",
    "B": "CGT", "D": "AGT", "H": "ACT", "V": "ACG", "N": "ACGT",
}

# IUPAC complement of each code.
COMPLEMENT = {
    "A": "T", "T": "A", "C": "G", "G": "C",
    "R": "Y", "Y": "R", "S": "S", "W": "W", "K": "M", "M": "K",
    "B": "V", "V": "B", "D": "H", "H": "D", "N": "N",
}


class DamagedInput(Exception):
    """The sequence file is damaged; processing must stop."""


class UsageError(Exception):
    """The command line or the file cannot be used at all."""


def reverse_complement(site):
    return "".join(COMPLEMENT[c] for c in reversed(site))


def check_site(site):
    site = site.upper()
    if not site:
        raise UsageError("the recognition site is empty")
    bad = sorted({c for c in site if c not in IUPAC_SETS})
    if bad:
        raise UsageError("recognition site has non-IUPAC characters: " + " ".join(bad))
    return site


def read_fasta(path, notes):
    """Return a list of (id, sequence) tuples. Raise DamagedInput or UsageError."""
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        raise UsageError(f"cannot read {path}: {exc.strerror}")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise DamagedInput("file is not UTF-8 text")

    records = []
    current = None
    crlf = False
    spaces = False
    for lineno, line in enumerate(text.split("\n"), start=1):
        if line.endswith("\r"):
            crlf = True
            line = line[:-1]
        if not line.strip():
            continue  # blank lines between records are fine
        if line.startswith(">"):
            header = line[1:].strip()
            if not header:
                raise DamagedInput(f"line {lineno}: header has no identifier")
            if current is not None and not current["parts"]:
                raise DamagedInput(
                    f"line {lineno}: record '{current['id']}' has no sequence (file truncated?)")
            current = {"id": header.split()[0], "parts": []}
            records.append(current)
        else:
            if current is None:
                raise DamagedInput(f"line {lineno}: sequence data before the first '>' header")
            stripped = line.strip()
            if re.search(r"\s", stripped):
                spaces = True
            compact = "".join(stripped.split())
            bad = sorted({c for c in compact if c.upper() not in IUPAC_SETS})
            if bad:
                shown = " ".join(repr(c) for c in bad)
                raise DamagedInput(
                    f"line {lineno}: record '{current['id']}' has non-nucleotide characters {shown}")
            current["parts"].append(compact)

    if not records:
        raise DamagedInput("no FASTA records found")
    if not records[-1]["parts"]:
        raise DamagedInput(
            f"record '{records[-1]['id']}' has no sequence (file truncated?)")

    if crlf:
        notes.append("file has Windows (CRLF) line endings; handled normally")
    if spaces:
        notes.append("sequence lines contain spaces or tabs; they were removed")

    result = []
    seen = set()
    for rec in records:
        seq = "".join(rec["parts"])
        ident = rec["id"]
        if ident in seen:
            notes.append(f"{ident}: identifier appears more than once; both rows are reported")
        seen.add(ident)
        if seq != seq.upper():
            notes.append(f"{ident}: lowercase bases (soft-masked); treated as uppercase")
        seq = seq.upper()
        ambiguous = sorted({c for c in seq if c not in "ACGT"})
        if ambiguous:
            count = sum(1 for c in seq if c not in "ACGT")
            notes.append(
                f"{ident}: {count} ambiguous base(s) ({' '.join(ambiguous)}); "
                "a site letter matches only the same base, and N in the site matches any base")
        result.append((ident, seq))
    return result


def find_starts(seq, site, circular):
    """0-based start positions of every (possibly overlapping) match of site."""
    pattern = "".join("[" + IUPAC_SETS[c] + "]" for c in site)
    regex = re.compile("(?=(" + pattern + "))")
    n = len(seq)
    if circular:
        # Repeat the sequence so matches that cross the origin are found.
        reps = (len(site) - 1) // n + 2
        text = seq * reps
        return [m.start() for m in regex.finditer(text) if m.start() < n]
    return [m.start() for m in regex.finditer(seq)]


def digest(seq, site, offset, circular, notes, ident):
    """Return (site_count, cuts, fragments) for one sequence."""
    n = len(seq)
    length = len(site)
    raw_cuts = []
    count = 0

    # Forward strand: cut is offset bases into the site.
    for start in find_starts(seq, site, circular):
        raw_cuts.append(start + offset)
        count += 1

    # Reverse strand: only for non-palindromic sites, so that palindromes
    # are not counted twice. The reverse-strand cut is mirrored to top-strand
    # coordinates: start + length - offset.
    rev = reverse_complement(site)
    if rev != site:
        for start in find_starts(seq, rev, circular):
            raw_cuts.append(start + length - offset)
            count += 1

    if circular:
        cuts = sorted({c % n for c in raw_cuts})
        if len(cuts) <= 1:
            fragments = [n]
        else:
            fragments = [cuts[i + 1] - cuts[i] for i in range(len(cuts) - 1)]
            fragments.append(cuts[0] + n - cuts[-1])
    else:
        outside = [c for c in raw_cuts if c <= 0 or c >= n]
        if outside:
            notes.append(
                f"{ident}: {len(outside)} cut(s) fall outside the linear sequence and were ignored")
        cuts = sorted({c for c in raw_cuts if 0 < c < n})
        bounds = [0] + cuts + [n]
        fragments = [bounds[i + 1] - bounds[i] for i in range(len(bounds) - 1)]

    return count, cuts, sorted(fragments, reverse=True)


def main(argv):
    parser = argparse.ArgumentParser(
        description="Cut DNA sequences with a restriction enzyme and report fragment sizes.")
    parser.add_argument("fasta", help="FASTA file of DNA sequences")
    parser.add_argument("site", help="recognition site, IUPAC letters, e.g. GAATTC")
    parser.add_argument("offset", type=int,
                        help="cut position relative to the start of the site (0 = before the site)")
    parser.add_argument("topology", choices=["linear", "circular"])
    args = parser.parse_args(argv)

    try:
        site = check_site(args.site)
        notes = []
        records = read_fasta(args.fasta, notes)
        rows = []
        for ident, seq in records:
            count, cuts, fragments = digest(
                seq, site, args.offset, args.topology == "circular", notes, ident)
            cut_text = ",".join(str(c) for c in cuts) if cuts else "-"
            rows.append(f"{ident}\t{count}\t{cut_text}\t{','.join(str(f) for f in fragments)}")
    except DamagedInput as exc:
        print(f"error: input file is damaged: {exc}", file=sys.stderr)
        print("No results were produced.", file=sys.stderr)
        return 1
    except UsageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    for note in notes:
        print(f"note: {note}", file=sys.stderr)
    print("id\tsites\tcuts\tfragments")
    for row in rows:
        print(row)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
