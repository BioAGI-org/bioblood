import common

MITOCHONDRIAL = "FFLLSSSSYY**CCWWLLLLPPPPHHQQRRRRIIMMTTTTNNKKSS**VVVVAAAADDEEGGGG"


def answer(args: list[str]) -> str:
    common.expect_arguments(args, 2)
    code = genetic_code(args[1])
    counts = [0] * 64
    for record in common.read_fasta(args[0], "ACGTUN"):
        if len(record.seq) % 3 != 0:
            raise common.Refuse(f"{record.id} is not whole codons")
        seq = record.seq.replace("U", "T")
        for at in range(0, len(seq), 3):
            number = common.codon_number(seq[at : at + 3])
            if number is not None:
                counts[number] += 1
    text = "codon\tamino\tcount\tfraction\n"
    for a in "ACGT":
        for b in "ACGT":
            for c in "ACGT":
                codon = a + b + c
                place = common.codon_number(codon)
                if place is None:
                    continue
                amino = code[place]
                total = amino_total(code, counts, amino)
                fraction = "NA" if total == 0 else common.fixed(counts[place] / total, 4)
                text += f"{codon}\t{amino}\t{counts[place]}\t{fraction}\n"
    return text


def genetic_code(number: str) -> str:
    if number == "1" or number == "11":
        return common.STANDARD
    if number == "2":
        return MITOCHONDRIAL
    raise common.Refuse(f"unknown table: {number}")


def amino_total(code: str, counts: list[int], amino: str) -> int:
    total = 0
    for place in range(64):
        if code[place] == amino:
            total += counts[place]
    return total


if __name__ == "__main__":
    common.run(answer)
