import icontract

import common

LETTERS = "ACDEFGHIKLMNPQRSTVWY"
WEIGHTS = [
    89.0932, 121.1582, 133.1027, 147.1293, 165.1891, 75.0666, 155.1546, 131.1729, 146.1876, 131.1729,
    149.2113, 132.1179, 115.1305, 146.1445, 174.201, 105.0926, 119.1192, 117.1463, 204.2252, 181.1885,
]
HYDROPATHY = [
    1.8, 2.5, -3.5, -3.5, 2.8, -0.4, -3.2, 4.5, -3.9, 3.8, 1.9, -3.5, -1.6, -3.5, -4.5, -0.8, -0.7, 4.2, -0.9, -1.3,
]


@icontract.ensure(lambda result: result.startswith("id\tlength\tweight\tgravy\taromaticity\textinction\n"))
def answer(args: list[str]) -> str:
    common.expect_arguments(args, 1)
    text = "id\tlength\tweight\tgravy\taromaticity\textinction\n"
    for record in common.read_fasta(args[0], LETTERS + "*"):
        protein = without_stop(record.seq)
        if protein == "" or not common.all_in(protein, LETTERS):
            raise common.Refuse(f"bad protein: {record.id}")
        size = len(protein)
        weight = 0.0
        water = 0.0
        for letter in protein:
            place = LETTERS.index(letter)
            weight += WEIGHTS[place]
            water += HYDROPATHY[place]
        weight -= 18.0153 * (size - 1)
        aromatic = common.count_of(protein, "FWY") / size
        text += f"{record.id}\t{size}\t{common.fixed(weight, 2)}\t{common.fixed(water / size, 4)}"
        text += f"\t{common.fixed(aromatic, 4)}\t{extinction(protein)}\n"
    return text


def without_stop(seq: str) -> str:
    if seq.endswith("*"):
        return seq[: len(seq) - 1]
    return seq


@icontract.ensure(lambda result: result >= 0 and result % 5 == 0)
def extinction(protein: str) -> int:
    tyrosines = common.count_of(protein, "Y")
    tryptophans = common.count_of(protein, "W")
    bridges = common.count_of(protein, "C") // 2
    return 1490 * tyrosines + 5500 * tryptophans + 125 * bridges


if __name__ == "__main__":
    common.run(answer)
