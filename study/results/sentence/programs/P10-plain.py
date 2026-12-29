"""Digest DNA sequences with a restriction enzyme and report fragment sizes.

Usage:
    ./run FASTA SITE OFFSET linear|circular

SITE is the recognition sequence (IUPAC letters allowed).
OFFSET is the number of site bases before the cut, so G^AATTC (EcoRI) is 1.
Any integer is accepted, so enzymes that cut outside their site also work.

Output is tab-separated, one line per FASTA record:
    id  sites  cuts  fragments
Cut positions are 0-based: a cut at c separates bases c-1 and c.
Fragments are listed largest first.  See ASSUMPTIONS.md for the rules.
"""
import argparse
import math
import re
import sys

from Bio import SeqIO

# Each IUPAC code and the set of plain bases it stands for.
# N in the site matches A, C, G or T; N in the sequence matches nothing.
IUPAC = {
    "A": "A", "C": "C", "G": "G", "T": "T",
    "R": "AG", "Y": "CT", "S": "GC", "W": "AT", "K": "GT", "M": "AC",
    "B": "CGT", "D": "AGT", "H": "ACT", "V": "ACG", "N": "ACGT",
}
COMPLEMENT = str.maketrans("ACGTRYSWKMBDHVN", "TGCAYRSWMKVHDBN")


def revcomp(seq):
    return seq.translate(COMPLEMENT)[::-1]


def site_pattern(site):
    """Regex character classes for an IUPAC site, e.g. 'GRA' -> '[G][AG][A]'."""
    return "".join("[" + IUPAC[ch] + "]" for ch in site)


def scan(seq, site_len, pattern, circular):
    """0-based start positions of every (possibly overlapping) match of pattern.

    For a circular molecule, matches may run across the origin; each match is
    reported at its start, which is always in range(len(seq)).
    """
    n = len(seq)
    if n == 0:
        return []
    if circular:
        extra = site_len - 1
        reps = 1 + math.ceil(extra / n)
        text = (seq * reps)[: n + extra]
        starts = [m.start() for m in re.finditer("(?=(" + pattern + "))", text)]
        return [s for s in starts if s < n]
    return [m.start() for m in re.finditer("(?=(" + pattern + "))", seq)]


def digest(seq, site, offset, circular):
    """Return (number_of_sites, sorted_cut_positions, fragment_sizes_largest_first).

    The cut for a site on the top strand is at start + offset.  For a
    non-palindromic site we also scan the bottom strand (the reverse complement
    of the site).  A bottom-strand hit starting at s is cut at s + len(site) - offset,
    which is the same convention expressed in top-strand coordinates.
    """
    n = len(seq)
    m = len(site)
    if n == 0:
        return 0, [], []

    hits = []  # cut coordinates, before normalisation
    top_starts = scan(seq, m, site_pattern(site), circular)
    hits.extend(s + offset for s in top_starts)
    windows = set(top_starts)

    if revcomp(site) != site:
        bottom_starts = scan(seq, m, site_pattern(revcomp(site)), circular)
        hits.extend(s + m - offset for s in bottom_starts)
        # A window that matches on both strands is still one site.
        windows.update(bottom_starts)
    n_sites = len(windows)

    if circular:
        cuts = sorted({c % n for c in hits})
        if not cuts:
            return n_sites, [], [n]
        sizes = [b - a for a, b in zip(cuts, cuts[1:])]
        sizes.append(cuts[0] + n - cuts[-1])
    else:
        cuts = sorted({c for c in hits if 0 < c < n})
        bounds = [0] + cuts + [n]
        sizes = [b - a for a, b in zip(bounds, bounds[1:])]

    return n_sites, cuts, sorted(sizes, reverse=True)


def fmt_list(values):
    return ",".join(str(v) for v in values) if values else "-"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Cut DNA sequences with a restriction enzyme and report fragment sizes."
    )
    parser.add_argument("fasta", help="FASTA file with one or more sequences")
    parser.add_argument("site", help="recognition site, e.g. GAATTC (IUPAC letters allowed)")
    parser.add_argument("offset", type=int,
                        help="bases of the site before the cut, e.g. 1 for G^AATTC")
    parser.add_argument("topology", choices=["linear", "circular"],
                        help="linear DNA, or circular (plasmid)")
    args = parser.parse_args(argv)

    site = args.site.upper()
    if not site or any(ch not in IUPAC for ch in site):
        parser.error("SITE must be non-empty and use only IUPAC DNA letters (ACGTRYSWKMBDHVN)")

    try:
        records = list(SeqIO.parse(args.fasta, "fasta"))
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.fasta}: {exc}", file=sys.stderr)
        return 1

    circular = args.topology == "circular"
    print("id\tsites\tcuts\tfragments")
    for rec in records:
        seq = str(rec.seq).upper()
        n_sites, cuts, sizes = digest(seq, site, args.offset, circular)
        print(f"{rec.id}\t{n_sites}\t{fmt_list(cuts)}\t{fmt_list(sizes)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
