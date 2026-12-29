"""What does Biopython's own reader do with the kinds of damage in experiment E? Not planned.

`uv run --no-project --with biopython==1.89 python vague/library_reader.py` from `study`.
"""

import io

import Bio
from Bio import SeqIO

FASTA = {
    "empty file": "", "only blank lines": "\n\n", "text before the first record": "junk\n>a\nACGT\n",
    "record with no sequence": ">a\n>b\nACGT\n", "last record with no sequence": ">a\nACGT\n>b\n", "same name twice": ">a\nACGT\n>a\nGGGG\n",
    "digit in sequence": ">a\nAC1GT\n", "space inside sequence": ">a\nAC GT\n", "the letter ß in a protein": ">a\nMßK\n", "length not in threes": ">a\nACGT\n",
}
FASTQ = {
    "empty reads file": "", "empty read": "@a\nACGT\n+\nIIII\n@b\n\n+\n\n", "bad read in the middle": "@b\nACGT\n+\nII\n@a\nACGTACGT\n+\nIIIIIIII\n", "qualities cut short": "@a\nACGT\n+\nII\n", "too many qualities": "@a\nACGT\n+\nIIIIII\n",
    "last read cut after sequence": "@a\nACGT\n+\nIIII\n@b\nACGT\n", "last read cut after plus": "@a\nACGT\n+\nIIII\n@b\nACGT\n+\n", "no plus line": "@a\nACGT\n+\nIIII\n@b\nACGT\nIIII\n",
}
print(f"Biopython {Bio.__version__}, `Bio.SeqIO.parse`\n\n| Format | Damage | What the reader returns |\n|---|---|---|")
for form, cases in (("fasta", FASTA), ("fastq", FASTQ)):
    for name, text in cases.items():
        try:
            result = f"accepts: `{[(r.id, str(r.seq)) for r in SeqIO.parse(io.StringIO(text), form)]}`"
        except ValueError as error:
            result = "rejects: " + str(error).split(".")[0].replace("\n", " ")
        print(f"| {form} | {name} | {result} |")
