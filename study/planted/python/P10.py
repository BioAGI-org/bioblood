from enum import Enum

import common

LETTERS = "ACGTRYSWKMBDHVN"
STANDS_FOR = ["A", "C", "G", "T", "AG", "CT", "CG", "AT", "GT", "AC", "CGT", "AGT", "ACT", "ACG", "ACGT"]


class Shape(Enum):
    LINEAR = 1
    CIRCULAR = 2


def answer(args: list[str]) -> str:
    common.expect_arguments(args, 4)
    site = args[1].upper()
    if site == "" or not common.all_in(site, LETTERS):
        raise common.Refuse("bad site")
    offset = common.whole(args[2], 0, len(site))
    shape = read_shape(args[3])
    text = "id\tsites\tcuts\tfragments\n"
    for record in common.read_fasta(args[0], LETTERS):
        size = len(record.seq)
        sites = find_sites(record.seq, site, shape)
        cuts = cut_places(sites, offset, size, shape)
        fragments = fragment_lengths(cuts, size, shape)
        shown = "-" if not cuts else ",".join(str(cut) for cut in cuts)
        lengths = ",".join(str(length) for length in fragments)
        text += f"{record.id}\t{len(sites)}\t{shown}\t{lengths}\n"
    return text


def read_shape(word: str) -> Shape:
    if word == "linear":
        return Shape.LINEAR
    if word == "circular":
        return Shape.CIRCULAR
    raise common.Refuse(f"unknown shape: {word}")


def find_sites(seq: str, site: str, shape: Shape) -> list[int]:
    size = len(seq)
    if len(site) > size:
        return []
    starts = size
    if shape == Shape.LINEAR:
        starts = size - len(site) + 1
    return [start for start in range(starts) if matches(seq, site, start)]


def matches(seq: str, site: str, start: int) -> bool:
    for k in range(len(site)):
        letter = seq[(start + k) % len(seq)]
        if not common.all_in(bases(letter), bases(site[k])):
            return False
    return True


def bases(letter: str) -> str:
    return STANDS_FOR[LETTERS.index(letter)]


def cut_places(sites: list[int], offset: int, size: int, shape: Shape) -> list[int]:
    cuts: list[int] = []
    for start in sites:
        cut = start + offset
        if shape == Shape.CIRCULAR:
            cut = cut % size
        elif cut == 0 or cut == size:
            continue
        if cut not in cuts:
            cuts.append(cut)
    cuts.sort()
    return cuts


def fragment_lengths(cuts: list[int], size: int, shape: Shape) -> list[int]:
    if not cuts:
        return [size]
    lengths: list[int] = []
    for k in range(1, len(cuts)):
        lengths.append(cuts[k] - cuts[k - 1])
    first = cuts[0]
    last = size - cuts[-1]
    if shape == Shape.CIRCULAR:
        lengths.append(first + last)
    else:
        lengths.append(first)
        lengths.append(last)
    lengths.sort(reverse=True)
    return lengths


if __name__ == "__main__":
    common.run(answer)
