"""Check PCR primers: length, GC content, self-complementarity and melting temperature.

Usage: ./run primers.tsv

Input: tab-separated, one primer per line, no header: name<TAB>sequence.
Output (stdout): tab-separated table with a header line.
"""

import sys

from Bio.Seq import Seq
from Bio.SeqUtils import MeltingTemp as mt

VALID_BASES = set("ACGT")


def check_primer(name, seq):
    """Return the output row (as strings) for one primer sequence."""
    length = len(seq)
    gc = sum(1 for b in seq if b in "GC")
    gc_percent = 100.0 * gc / length
    self_comp = seq == str(Seq(seq).reverse_complement())
    tm = mt.Tm_NN(
        seq,
        nn_table=mt.DNA_NN3,  # Allawi & SantaLucia 1997
        dnac1=25,  # nM, first strand
        dnac2=25,  # nM, second strand
        selfcomp=self_comp,  # uses the self-complementary correction
        Na=50,  # mM sodium
        saltcorr=5,  # default Tm_NN salt correction (as in Primer3)
    )
    return [
        name,
        str(length),
        f"{gc_percent:.2f}",
        "yes" if self_comp else "no",
        f"{tm:.2f}",
    ]


def read_primers(path):
    """Yield (line_number, name, sequence) for each non-blank line."""
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            fields = line.split("\t")
            if len(fields) != 2:
                raise ValueError(
                    f"line {number}: expected 2 tab-separated columns (name, sequence), got {len(fields)}"
                )
            name, seq = fields[0].strip(), fields[1].strip().upper()
            bad = set(seq) - VALID_BASES
            if not seq:
                raise ValueError(f"line {number}: empty sequence for '{name}'")
            if bad:
                raise ValueError(
                    f"line {number}: '{name}' has non-ACGT characters: {''.join(sorted(bad))}"
                )
            if len(seq) < 10:
                print(
                    f"warning: line {number}: '{name}' is only {len(seq)} bases; "
                    "the melting temperature is not reliable for very short sequences",
                    file=sys.stderr,
                )
            yield number, name, seq


def main(argv):
    if len(argv) != 2:
        print("usage: ./run primers.tsv", file=sys.stderr)
        return 2
    try:
        rows = [check_primer(name, seq) for _, name, seq in read_primers(argv[1])]
    except (OSError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    print("\t".join(["name", "length", "gc_percent", "self_complementary", "tm"]))
    for row in rows:
        print("\t".join(row))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
