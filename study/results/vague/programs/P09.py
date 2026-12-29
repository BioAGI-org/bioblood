"""Remove duplicate sequences from a FASTA file, counting copies.

Two records are duplicates if their sequences are identical, ignoring case,
or if one is the reverse complement of the other (opposite strand).

Output goes to stdout: one record per distinct sequence, in the order each
first appeared. The header is ">ID size=N", where ID is the first record's id
and N is the total number of copies seen, both strands included.

Usage: ./run FILE.fasta
"""

import sys

from Bio import SeqIO
from Bio.Seq import reverse_complement

# IUPAC nucleotide codes (including U, so RNA works too).
NUCLEOTIDE_LETTERS = set("ACGTUNRYSWKMBDHV")


def canonical_key(seq):
    """Return one key shared by a sequence and its reverse complement.

    Non-nucleotide sequences (e.g. protein) get no reverse-complement
    matching: the key is just the uppercase sequence.
    """
    upper = seq.upper()
    if not set(upper) <= NUCLEOTIDE_LETTERS:
        return upper
    return min(upper, reverse_complement(upper))


def dedupe(path):
    """Yield (record, count) for each distinct sequence, in first-seen order."""
    groups = {}  # key -> [first_record, count]
    with open(path) as handle:
        for record in SeqIO.parse(handle, "fasta"):
            key = canonical_key(str(record.seq))
            if key in groups:
                groups[key][1] += 1
            else:
                groups[key] = [record, 1]
    for record, count in groups.values():
        yield record, count


def main(argv):
    if len(argv) != 1:
        print("usage: ./run FILE.fasta", file=sys.stderr)
        return 2
    path = argv[0]
    try:
        out = []
        for record, count in dedupe(path):
            out.append(f">{record.id} size={count}")
            out.append(str(record.seq))
    except FileNotFoundError:
        print(f"error: no such file: {path}", file=sys.stderr)
        return 1
    except (ValueError, OSError) as exc:
        print(f"error: could not read {path} as FASTA: {exc}", file=sys.stderr)
        return 1
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
