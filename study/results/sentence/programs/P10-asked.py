#!/usr/bin/env python3
"""Digest DNA sequences from a FASTA file with a restriction site.

Usage:
    ./run FILE SITE OFFSET linear|circular

Writes a tab-separated table to stdout (id, sites, cuts, fragments) and
warnings about anything odd to stderr. If the input file is damaged, nothing
is written to stdout and the program exits with status 1.

Coordinates are 0-based. A site found starting at position s is cut at
s + OFFSET, meaning the cut lies between base (cut - 1) and base (cut).
EcoRI (G^AATTC) is therefore SITE=GAATTC, OFFSET=1.
"""
import argparse
import io
import re
import sys
from collections import Counter

from Bio import SeqIO

# IUPAC nucleotide codes -> the set of bases each one stands for.
IUPAC = {
    "A": "A", "C": "C", "G": "G", "T": "T",
    "R": "AG", "Y": "CT", "S": "GC", "W": "AT", "K": "GT", "M": "AC",
    "B": "CGT", "D": "AGT", "H": "ACT", "V": "ACG", "N": "ACGT",
}
# Complement of each IUPAC code.
COMPLEMENT = {
    "A": "T", "C": "G", "G": "C", "T": "A", "R": "Y", "Y": "R",
    "S": "S", "W": "W", "K": "M", "M": "K", "B": "V", "V": "B",
    "D": "H", "H": "D", "N": "N",
}
PLAIN_BASES = set("ACGT")


class InputError(Exception):
    """The input file or arguments are damaged or invalid. Stop without output."""


def revcomp(seq):
    return "".join(COMPLEMENT[c] for c in reversed(seq))


def site_regex(site):
    """Regex matching a (possibly IUPAC-ambiguous) site on one strand."""
    parts = []
    for ch in site:
        bases = IUPAC[ch]
        parts.append(bases if len(bases) == 1 else "[" + bases + "]")
    return "".join(parts)


def find_starts(text, pattern, limit):
    """All start positions (overlaps included) of pattern in text, below limit."""
    return [m.start() for m in re.finditer("(?=" + pattern + ")", text) if m.start() < limit]


def digest(seq, site, offset, topology):
    """Return (n_sites, cuts, fragments, warnings) for one sequence.

    seq is upper-case and already validated. site is upper-case IUPAC.
    """
    warnings = []
    length = len(seq)
    k = len(site)
    if k > length:
        warnings.append(f"sequence ({length} bp) is shorter than the site ({k} bp); no sites")
        return 0, [], [length], warnings

    # For circular DNA, let matches run across the origin by appending the
    # first k-1 bases. Only starts inside the real sequence are kept.
    text = seq + seq[: k - 1] if topology == "circular" else seq

    # Forward-strand hits: cut at s + offset.
    fwd_starts = find_starts(text, site_regex(site), length)
    cut_positions = [s + offset for s in fwd_starts]
    n_sites = len(fwd_starts)

    # Reverse-strand hits, for non-palindromic sites only. A palindromic site
    # is the same site on both strands, so it is counted once.
    rc = revcomp(site)
    if rc != site:
        rev_starts = find_starts(text, site_regex(rc), length)
        # On the reverse strand the cut sits offset bases in from the site's
        # 5' end on that strand, which is offset bases from the right edge here.
        cut_positions += [s + k - offset for s in rev_starts]
        n_sites += len(rev_starts)

    if topology == "circular":
        cuts = sorted({c % length for c in cut_positions})
    else:
        kept = sorted({c for c in cut_positions if 0 < c < length})
        dropped = sorted({c for c in cut_positions if not 0 < c < length})
        if dropped:
            warnings.append(
                f"{len(dropped)} cut(s) fall outside the linear molecule and were ignored "
                f"(positions {', '.join(str(c) for c in dropped)})"
            )
        cuts = kept

    if len({c % length if topology == "circular" else c for c in cut_positions}) < len(cut_positions):
        warnings.append("two or more sites share a cut position; cut counted once")

    if topology == "circular":
        if len(cuts) <= 1:
            fragments = [length]
        else:
            points = cuts + [cuts[0] + length]
            fragments = [points[i + 1] - points[i] for i in range(len(cuts))]
    else:
        points = [0] + cuts + [length]
        fragments = [points[i + 1] - points[i] for i in range(len(points) - 1)]

    if sum(fragments) != length:
        raise AssertionError("fragment sizes do not add up to the sequence length")
    return n_sites, cuts, fragments, warnings


def read_records(path):
    """Read and validate a FASTA file. Raises InputError if it is damaged."""
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError as err:
        raise InputError(f"cannot read {path!r}: {err.strerror}")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as err:
        raise InputError(f"file is not valid UTF-8 text (byte offset {err.start}); damaged or binary")

    nonblank = [line for line in text.splitlines() if line.strip()]
    if not nonblank:
        raise InputError("file is empty")
    if not nonblank[0].startswith(">"):
        raise InputError("file does not start with a FASTA header line ('>')")

    try:
        records = list(SeqIO.parse(io.StringIO(text), "fasta"))
    except ValueError as err:
        raise InputError(f"cannot parse FASTA: {err}")
    if not records:
        raise InputError("no FASTA records found")

    seen_ids = Counter(r.id for r in records)
    checked = []
    for rec in records:
        seq = str(rec.seq).upper()
        label = rec.id or "(no id)"
        if not rec.id:
            raise InputError("a record has an empty header line")
        if not seq:
            raise InputError(f"record {label!r} has no sequence (truncated or damaged file?)")
        bad = Counter(c for c in seq if c not in IUPAC)
        if bad:
            shown = ", ".join(f"{c!r} x{n}" for c, n in sorted(bad.items()))
            raise InputError(f"record {label!r} contains non-sequence characters: {shown}")
        checked.append((label, seq))
    return checked, seen_ids


def validate_site(site):
    site = site.upper()
    if not site:
        raise InputError("the recognition site is empty")
    bad = sorted(set(c for c in site if c not in IUPAC))
    if bad:
        raise InputError(f"site {site!r} has characters that are not IUPAC nucleotide codes: {bad}")
    return site


def record_warnings(label, seq):
    """Odd but non-fatal features of one record."""
    notes = []
    ambiguous = Counter(c for c in seq if c not in PLAIN_BASES)
    if ambiguous:
        shown = ", ".join(f"{c} x{n}" for c, n in sorted(ambiguous.items()))
        notes.append(f"contains ambiguous bases ({shown}); sites that overlap them cannot match plain site letters")
    return notes


def main(argv=None):
    parser = argparse.ArgumentParser(description="Digest DNA sequences with a restriction site.")
    parser.add_argument("fasta", help="FASTA file of DNA sequences")
    parser.add_argument("site", help="recognition site, IUPAC letters, e.g. GAATTC")
    parser.add_argument("offset", type=int, help="cut position relative to the start of the site (0-based)")
    parser.add_argument("topology", type=str.lower, choices=["linear", "circular"])
    args = parser.parse_args(argv)

    try:
        site = validate_site(args.site)
        records, seen_ids = read_records(args.fasta)
    except InputError as err:
        print(f"ERROR: {err}", file=sys.stderr)
        print("No output written.", file=sys.stderr)
        return 1

    # All checks passed. Now do the work and print.
    for ident, count in seen_ids.items():
        if count > 1:
            print(f"WARNING [{ident}]: id appears {count} times in the file", file=sys.stderr)
    if args.offset < 0 or args.offset > len(site):
        print(
            f"NOTE: offset {args.offset} lies outside the site ({len(site)} bp); "
            "this is fine for enzymes that cut away from their site",
            file=sys.stderr,
        )

    lines = ["id\tsites\tcuts\tfragments"]
    for label, seq in records:
        for note in record_warnings(label, seq):
            print(f"WARNING [{label}]: {note}", file=sys.stderr)
        n_sites, cuts, fragments, warnings = digest(seq, site, args.offset, args.topology)
        for note in warnings:
            print(f"WARNING [{label}]: {note}", file=sys.stderr)
        cut_text = ",".join(str(c) for c in cuts) if cuts else "-"
        frag_text = ",".join(str(f) for f in sorted(fragments, reverse=True))
        lines.append(f"{label}\t{n_sites}\t{cut_text}\t{frag_text}")

    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
