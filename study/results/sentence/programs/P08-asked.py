"""Codon usage and synonymous-codon share for a FASTA file of gene sequences.

Usage:  ./run FILE.fasta TABLE      (TABLE is an NCBI genetic code: 1, 2 or 11)

Writes a tab-separated table to stdout: one row per DNA codon (alphabetical),
its amino acid ('*' for stop), how often it occurs, and its share of the
codons for that amino acid. Notes about odd but usable input go to stderr.
Damaged input stops the program with exit status 1 and no table.
"""
import sys
from collections import Counter, defaultdict

from Bio import SeqIO
from Bio.Data import CodonTable

TABLES = ("1", "2", "11")
UNAMBIGUOUS = frozenset("ACGT")
# Any codon containing one of these is ambiguous and is skipped, not resolved.
IUPAC_AMBIGUOUS = frozenset("RYSWKMBDHVN")
MAX_LISTED = 10  # per kind of note, how many lines to show before summarising


class DamagedInput(Exception):
    """The input file cannot be trusted; the program must stop."""


def codon_to_amino(table_id):
    """Map all 64 DNA codons to one-letter amino acids; stop codons map to '*'."""
    code = CodonTable.unambiguous_dna_by_id[table_id]
    mapping = dict(code.forward_table)
    for stop in code.stop_codons:
        mapping[stop] = "*"
    assert len(mapping) == 64, "genetic code should cover all 64 codons"
    return mapping


def load_records(path):
    """Parse the FASTA file, or raise DamagedInput."""
    try:
        records = list(SeqIO.parse(path, "fasta"))
    except (OSError, ValueError) as exc:  # UnicodeDecodeError is a ValueError
        raise DamagedInput(f"cannot read {path!r} as FASTA ({exc})") from exc
    if not records:
        raise DamagedInput("no FASTA records found (empty file, or no '>' header line)")
    return records


def analyse(records, table_id):
    """Count codons. Return (counts, notes, skipped). Raise DamagedInput on damage.

    notes is a dict: kind -> list of messages (odd but usable input).
    """
    code = codon_to_amino(table_id)
    stops = {codon for codon, aa in code.items() if aa == "*"}
    counts = Counter()
    notes = defaultdict(list)
    skipped = 0
    seen_ids = set()

    for rec in records:
        rid = rec.id
        if not rid:
            notes["empty id"].append("a record has an empty header name")
        elif rid in seen_ids:
            notes["duplicate id"].append(f"record {rid!r} appears more than once")
        seen_ids.add(rid)

        raw = str(rec.seq)
        seq = raw.upper()
        if not seq:
            raise DamagedInput(f"record {rid!r} has a header but no sequence (truncated?)")
        if raw != seq:
            notes["lower case"].append(f"record {rid!r} has lower-case bases (converted)")
        bad = sorted(set(seq) - UNAMBIGUOUS - IUPAC_AMBIGUOUS)
        if bad:
            raise DamagedInput(
                f"record {rid!r} contains characters that are not DNA bases: {' '.join(bad)}"
            )
        if len(seq) % 3:
            raise DamagedInput(
                f"record {rid!r} has length {len(seq)}, not a multiple of 3 (truncated?)"
            )

        codons = [seq[i:i + 3] for i in range(0, len(seq), 3)]
        record_skipped = 0
        for i, codon in enumerate(codons):
            if not set(codon) <= UNAMBIGUOUS:
                record_skipped += 1
                continue
            counts[codon] += 1
            if codon in stops and i != len(codons) - 1:
                notes["internal stop"].append(
                    f"record {rid!r}: stop codon {codon} at codon {i + 1} of {len(codons)}"
                )
        if record_skipped:
            skipped += record_skipped
            notes["ambiguous codon"].append(
                f"record {rid!r}: {record_skipped} ambiguous codon(s) skipped"
            )
        if codons[-1] not in stops:
            notes["no terminal stop"].append(
                f"record {rid!r} does not end with a stop codon"
            )

    return counts, notes, skipped, code


def print_table(counts, code, out):
    totals = Counter()
    for codon, aa in code.items():
        totals[aa] += counts[codon]
    print("codon\tamino\tcount\tfraction", file=out)
    for codon in sorted(code):
        aa = code[codon]
        n = counts[codon]
        total = totals[aa]
        fraction = f"{n / total:.4f}" if total else "NA"
        print(f"{codon}\t{aa}\t{n}\t{fraction}", file=out)


def report_notes(notes):
    for kind, messages in notes.items():
        for msg in messages[:MAX_LISTED]:
            print(f"note: {kind}: {msg}", file=sys.stderr)
        if len(messages) > MAX_LISTED:
            print(f"note: {kind}: ... and {len(messages) - MAX_LISTED} more", file=sys.stderr)


def main(argv):
    if len(argv) != 3:
        print("usage: ./run FILE.fasta TABLE   (TABLE is 1, 2 or 11)", file=sys.stderr)
        return 2
    path, table_arg = argv[1], argv[2]
    if table_arg not in TABLES:
        print(f"error: TABLE must be 1, 2 or 11, not {table_arg!r}", file=sys.stderr)
        return 2

    try:
        records = load_records(path)
        counts, notes, skipped, code = analyse(records, int(table_arg))
    except DamagedInput as exc:
        print(f"error: stopping, the file looks damaged: {exc}", file=sys.stderr)
        return 1

    report_notes(notes)
    print(
        f"info: {len(records)} record(s), {sum(counts.values())} codon(s) counted, "
        f"{skipped} ambiguous codon(s) skipped, genetic code {table_arg}",
        file=sys.stderr,
    )
    print_table(counts, code, sys.stdout)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except BrokenPipeError:  # e.g. piped into head
        sys.exit(0)
