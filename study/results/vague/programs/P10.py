"""Cut DNA sequences with a restriction enzyme and report fragment sizes.

Usage:
    ./run sequences.fasta SITE OFFSET linear|circular

SITE is the recognition sequence as written (IUPAC letters allowed).
OFFSET is where the enzyme cuts, counted in bases from the first base of the
site as written (negative or past the end of the site is allowed).
Output is one tab-separated row per FASTA record:
    id, sites, cuts, fragments
Cuts are the number of bases to the left of each cut (1-based position of the
last base before the cut). Fragments are sorted largest first.
"""

import argparse
import re
import sys

from Bio import SeqIO

IUPAC = {
    "A": "A", "C": "C", "G": "G", "T": "T", "U": "T",
    "R": "[AG]", "Y": "[CT]", "S": "[GC]", "W": "[AT]", "K": "[GT]",
    "M": "[AC]", "B": "[CGT]", "D": "[AGT]", "H": "[ACT]", "V": "[ACG]",
    "N": "[ACGT]",
}
COMPLEMENT = str.maketrans("ACGTUYRSWKMBDHVN", "TGCAAKYSWMKVHDBN")


def site_pattern(site):
    """Regex for a site, written so that overlapping matches are all found."""
    return "".join(IUPAC[c] for c in site)


def reverse_complement(site):
    return site.translate(COMPLEMENT)[::-1]


def find_cuts(seq, site, offset, circular):
    """Return (number_of_sites, sorted_cut_positions) for one sequence."""
    length = len(seq)
    k = len(site)
    if k == 0 or k > length:
        return 0, []

    # For a circular molecule, scan past the end so sites that cross the
    # origin are found. Matches must start inside the sequence.
    scan = seq + seq[: k - 1] if circular else seq

    strands = [(site_pattern(site), False)]
    rc = reverse_complement(site)
    if rc != site:  # palindromic sites are already found on the forward strand
        strands.append((site_pattern(rc), True))

    n_sites = 0
    cuts = set()
    for pattern, on_reverse in strands:
        for m in re.finditer(f"(?=({pattern}))", scan):
            start = m.start()
            if start >= length:
                continue
            n_sites += 1
            if on_reverse:
                # Site is read on the bottom strand; the offset is counted from
                # its 5' end, which is the right-hand end on the top strand.
                pos = start + k - offset
            else:
                pos = start + offset
            if circular:
                cuts.add(pos % length)
            elif 0 < pos < length:
                cuts.add(pos)
    return n_sites, sorted(cuts)


def fragment_sizes(length, cuts, circular):
    if length == 0:
        return []
    if circular:
        if not cuts:
            return [length]
        sizes = [cuts[i + 1] - cuts[i] for i in range(len(cuts) - 1)]
        sizes.append(cuts[0] + length - cuts[-1])
    else:
        points = [0] + cuts + [length]
        sizes = [b - a for a, b in zip(points, points[1:]) if b > a]
    return sorted(sizes, reverse=True)


def parse_args(argv):
    parser = argparse.ArgumentParser(description="In-silico restriction digest.")
    parser.add_argument("fasta", help="FASTA file of DNA sequences")
    parser.add_argument("site", help="recognition site, e.g. GAATTC")
    parser.add_argument("offset", type=int, help="cut position relative to the site start")
    parser.add_argument("topology", choices=["linear", "circular"])
    args = parser.parse_args(argv)
    args.site = args.site.upper()
    if not args.site or any(c not in IUPAC for c in args.site):
        parser.error("SITE must contain only IUPAC DNA letters")
    return args


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    circular = args.topology == "circular"
    try:
        records = list(SeqIO.parse(args.fasta, "fasta"))
    except OSError as err:
        print(f"error: cannot read {args.fasta}: {err}", file=sys.stderr)
        return 2

    print("id\tsites\tcuts\tfragments")
    for record in records:
        seq = str(record.seq).upper()
        n_sites, cuts = find_cuts(seq, args.site, args.offset, circular)
        sizes = fragment_sizes(len(seq), cuts, circular)
        cut_text = ",".join(map(str, cuts)) if cuts else "-"
        size_text = ",".join(map(str, sizes)) if sizes else "-"
        print(f"{record.id}\t{n_sites}\t{cut_text}\t{size_text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
