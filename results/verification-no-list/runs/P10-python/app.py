from enum import Enum

import icontract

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


@icontract.ensure(lambda result: result == sorted(set(result)))
@icontract.ensure(
    lambda seq, site, shape, result: all(
        0 <= start < len(seq) and (shape == Shape.CIRCULAR or start + len(site) <= len(seq)) for start in result
    )
)
@icontract.require(lambda seq, site: len(seq) >= 1 and len(site) >= 1 and all(l in LETTERS for l in seq + site))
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


@icontract.ensure(lambda result: result == sorted(set(result)))
@icontract.ensure(
    lambda size, shape, result: all((0 <= cut < size) if shape == Shape.CIRCULAR else (0 < cut < size) for cut in result)
)
@icontract.require(
    lambda sites, offset, size, shape: size >= 1
    and 0 <= offset
    and all(0 <= s < size for s in sites)
    and (shape == Shape.CIRCULAR or all(s + offset <= size for s in sites))
)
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


@icontract.ensure(lambda size, result: sum(result) == size)
@icontract.ensure(lambda result: all(length > 0 for length in result) and result == sorted(result, reverse=True))
@icontract.require(lambda cuts, size, shape: size >= 1 and cuts == sorted(set(cuts)) and all((0 <= c < size) if shape == Shape.CIRCULAR else (0 < c < size) for c in cuts))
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
