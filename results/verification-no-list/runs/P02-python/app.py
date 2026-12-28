from dataclasses import dataclass

import icontract

import common

BIGGEST = 10**18


@dataclass
class Orf:
    strand: str
    start: int
    end: int
    protein: str


@icontract.ensure(lambda result: result.startswith("id\tstrand\tstart\tend\tlength\tprotein\n"))
@icontract.ensure(lambda result: all(line.count("\t") == 5 for line in result.splitlines()))
def answer(args: list[str]) -> str:
    common.expect_arguments(args, 2)
    min_length = common.whole(args[1], 1, BIGGEST)
    text = "id\tstrand\tstart\tend\tlength\tprotein\n"
    for record in common.read_fasta(args[0], "ACGTN"):
        size = len(record.seq)
        found = find_orfs(record.seq, "+")
        for orf in find_orfs(common.reverse_complement(record.seq), "-"):
            start = size - orf.end + 1
            end = size - orf.start + 1
            found.append(Orf(strand=orf.strand, start=start, end=end, protein=orf.protein))
        found.sort(key=lambda orf: (orf.start, orf.end, orf.strand))
        for orf in found:
            length = len(orf.protein)
            if length >= min_length:
                text += f"{record.id}\t{orf.strand}\t{orf.start}\t{orf.end}\t{length}\t{orf.protein}\n"
    return text


@icontract.ensure(lambda strand, result: all(orf.strand == strand for orf in result))
@icontract.ensure(lambda result: all(orf.start < orf.end for orf in result))
@icontract.ensure(lambda result: all("*" not in orf.protein for orf in result))
@icontract.ensure(lambda result: all(orf.end - orf.start + 1 == 3 * (len(orf.protein) + 1) for orf in result))
def find_orfs(seq: str, strand: str) -> list[Orf]:
    """Positions count from 1 along `seq`."""
    found: list[Orf] = []
    for frame in range(3):
        start: int | None = None
        protein = ""
        at = frame
        while at + 3 <= len(seq):
            codon = seq[at : at + 3]
            amino = common.translate_codon(codon)
            if start is None and codon == "ATG":
                start = at
            if start is not None:
                if amino == "*":
                    found.append(Orf(strand=strand, start=start + 1, end=at + 3, protein=protein))
                    start = None
                    protein = ""
                else:
                    protein += amino
            at += 3
    return found


if __name__ == "__main__":
    common.run(answer)
