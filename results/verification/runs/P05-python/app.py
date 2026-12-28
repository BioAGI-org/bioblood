import icontract

import common


def answer(args: list[str]) -> str:
    common.expect_arguments(args, 2)
    reference = read_one(args[0])
    sample = read_one(args[1])
    check_gene(reference)
    if len(sample) != len(reference):
        raise common.Refuse("the sequences have different lengths")
    text = "codon\treference\tsample\tchange\teffect\n"
    for index in range(len(reference) // 3):
        old = reference[3 * index : 3 * index + 3]
        new = sample[3 * index : 3 * index + 3]
        if old == new:
            continue
        before = common.translate_codon(old)
        after = common.translate_codon(new)
        effect = describe(index, before, after)
        text += f"{index + 1}\t{old}\t{new}\t{before}{index + 1}{after}\t{effect}\n"
    return text


def read_one(path: str) -> str:
    records = common.read_fasta(path, "ACGT")
    if len(records) != 1:
        raise common.Refuse(f"{path} must have one record")
    return records[0].seq


def check_gene(gene: str) -> None:
    if len(gene) % 3 != 0 or not gene.startswith("ATG"):
        raise common.Refuse("the reference is not a complete gene")
    last = len(gene) // 3 - 1
    for index in range(last + 1):
        stop = common.translate_codon(gene[3 * index : 3 * index + 3]) == "*"
        if stop != (index == last):
            raise common.Refuse("the reference must have one stop codon, at the end")


@icontract.ensure(
    lambda index, before, after, result: result
    == (
        "start_lost"
        if index == 0
        else "synonymous"
        if before == after
        else "nonsense"
        if after == "*"
        else "stop_lost"
        if before == "*"
        else "missense"
    )
)
def describe(index: int, before: str, after: str) -> str:
    if index == 0:
        return "start_lost"
    if before == after:
        return "synonymous"
    if after == "*":
        return "nonsense"
    if before == "*":
        return "stop_lost"
    return "missense"


if __name__ == "__main__":
    common.run(answer)
