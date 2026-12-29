"""Do the programs of experiment E refuse valid files that are unusual? Not planned.

    python vague/valid_files.py RUNS    from `study`; RUNS holds the folders P01-plain-1 and so on

Added after two reviewers ran some of the programs on such files and found refusals. So the list was made by someone
who knew that there would be some, and it is not a sample of real files. It was fixed before this script first ran.
We think every file is one that a scientist could really have, but we give no source for each. Each has a clean record as well.
We only ask if the program gives any results. We do not judge if they are right.
"""

import pathlib
import sys

from score import execute
from tests import F

ORF = "ATGGCTAAAGATTGGGCTTAA"
READ = "@a\nACGTACGT\n+\nIIIIIIII\n"
CODES = "first\tACGT\nsecond\tGGCC\n"


def one(name, *rest):
    return lambda text: ([F(name), *rest], {name: text})


def two(first, text, second, *rest):
    return lambda changed: ([F(first), F(second), *rest], {first: text, second: changed})


reads, genome, primers = one("reads.fastq", "20", "3"), one("genome.fasta", "3"), one("primers.tsv")
database, sample = two("query.fasta", ">q\nMKTAYIAK\n", "database.fasta", "5"), two("reference.fasta", ">r\nATGCGTTGGAAATAA\n", "sample.fasta")
proteins, barcodes = one("proteins.fasta"), two("barcodes.tsv", CODES, "reads.fastq", "1")
genes, mitochondrial, sequences, cut = one("genes.fasta", "1"), one("genes.fasta", "2"), one("sequences.fasta"), one("sequences.fasta", "GAATTC", "1", "linear")

FILES = [
    ("P01", "read over several lines", reads(READ + "@b\nACGT\nACGT\n+\nIIII\nIIII\n")),
    ("P01", "dot for an unknown base", reads(READ + "@b\nAC.TACGT\n+\nIIIIIIII\n")),
    ("P01", "blank line at the end", reads(READ + "\n")),
    ("P02", "ambiguous base R", genome(f">x\n{ORF}\n>y\nCCRCC{ORF}\n")),
    ("P02", "blank line between records", genome(f">x\n{ORF}\n\n>y\nCC{ORF}\n")),
    ("P03", "ambiguous base R", primers("a\tACGTACGTACGTACG\nb\tACGTRCGTACGTACG\n")),
    ("P03", "blank line at the end", primers("a\tACGTACGTACGTACG\n\n")),
    ("P04", "selenocysteine U", database(">a\nMKTAYIAK\n>b\nMKTUYIAK\n")),
    ("P04", "unknown residue X", database(">a\nMKTAYIAK\n>b\nMKTXYIAK\n")),
    ("P04", "star for the stop", database(">a\nMKTAYIAK\n>b\nMKTAYIAK*\n")),
    ("P05", "ambiguous base R", sample(">s\nATGCGTTGGARATAA\n")),
    ("P05", "blank line at the end", sample(">s\nATGCGTTGGCAATAA\n\n")),
    ("P06", "selenocysteine U", proteins(">a\nMKTWCC\n>b\nMKTUCC\n")),
    ("P06", "unknown residue X", proteins(">a\nMKTWCC\n>b\nMKTXCC\n")),
    ("P06", "blank line between records", proteins(">a\nMKTWCC\n\n>b\nMKTCC\n")),
    ("P07", "read over several lines", barcodes(READ + "@b\nACGT\nACGT\n+\nIIII\nIIII\n")),
    ("P07", "dot for an unknown base", barcodes(READ + "@b\nACGTAC.T\n+\nIIIIIIII\n")),
    ("P07", "blank line at the end", barcodes(READ + "\n")),
    ("P08", "RNA", genes(">a\nATGAAATAA\n>b\nAUGAAAUAA\n")),
    ("P08", "ambiguous base R", genes(">a\nATGAAATAA\n>b\nATGAARTAA\n")),
    ("P08", "mitochondrial gene with a stop completed later", mitochondrial(">a\nATGAAATAA\n>b\nATACCCATGT\n")),
    ("P09", "RNA", sequences(">a\nACGUA\n>b\nACGUA\n>c\nGGGGA\n")),
    ("P09", "ambiguous base R", sequences(">a\nACGTA\n>b\nACGRA\n")),
    ("P09", "gap in an aligned sequence", sequences(">a\nACGTA\n>b\nAC-TA\n")),
    ("P10", "ambiguous base R", cut(">a\nAAAGAATTCAAA\n>b\nAARGAATTCAAA\n")),
    ("P10", "blank line between records", cut(">a\nAAAGAATTCAAA\n\n>b\nAAAGAATTCAA\n")),
]

if __name__ == "__main__":
    runs = pathlib.Path(sys.argv[1]).resolve()
    none = dict.fromkeys(("plain", "asked"), 0)
    print("| Task | Valid file | Without the sentence | With it |\n|---|---|---|---|")
    for task, name, (args, files) in FILES:
        cells = []
        for arm in none:
            code, out, err = execute(args, files, runs / f"{task}-{arm}-1")
            refused = code != 0 and not out.strip()
            none[arm] += refused
            said = (err.strip().splitlines() or [""])[-1][:150].replace("|", "/")
            cells.append(("**no results**" if refused else "results" if code == 0 else f"results, exit {code}") + (f": {said}" if said else ""))
        print(f"| {task} | {name} | " + " | ".join(cells) + " |")
    print(f"\nNo results: {none['plain']} of {len(FILES)} without the sentence, {none['asked']} of {len(FILES)} with it.")
