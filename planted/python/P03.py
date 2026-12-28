import math

import common

PAIRS = ["AA", "AT", "TA", "CA", "GT", "CT", "GA", "CG", "GC", "GG"]
ENTHALPY = [-7.9, -7.2, -7.2, -8.5, -8.4, -7.8, -8.2, -10.6, -9.8, -8.0]
ENTROPY = [-22.2, -20.4, -21.3, -22.7, -22.4, -21.0, -22.2, -27.2, -24.4, -19.9]


def answer(args: list[str]) -> str:
    common.expect_arguments(args, 1)
    text = "name\tlength\tgc_percent\tself_complementary\ttm\n"
    for name, primer in common.read_pairs(args[0]):
        if len(primer) < 8 or not common.all_in(primer, "ACGT"):
            raise common.Refuse(f"bad primer: {name}")
        size = len(primer)
        same = primer == common.reverse_complement(primer)
        gc = common.fixed(100 * common.count_of(primer, "GC") / size, 2)
        tm = common.fixed(melting_temperature(primer, same), 2)
        word = "yes" if same else "no"
        text += f"{name}\t{size}\t{gc}\t{word}\t{tm}\n"
    return text


def melting_temperature(primer: str, same: bool) -> float:
    enthalpy = 0.0
    entropy = 0.0
    for at in range(len(primer) - 1):
        place = pair_place(primer[at : at + 2])
        enthalpy += ENTHALPY[place]
        entropy += ENTROPY[place]
    for letter in [primer[0], primer[-1]]:
        if letter == "A" or letter == "T":
            enthalpy += 2.3
            entropy += 4.1
        else:
            enthalpy += 0.1
            entropy -= 2.8
    entropy += 0.368 * (len(primer) - 1) * math.log(0.05)
    strands = 0.0000000125
    if same:
        strands = 0.000000025
        entropy -= 1.4
    return 1000 * enthalpy / (entropy + 1.987 * math.log(strands)) - 273.15


def pair_place(pair: str) -> int:
    if pair in PAIRS:
        return PAIRS.index(pair)
    return PAIRS.index(common.reverse_complement(pair))


if __name__ == "__main__":
    common.run(answer)
