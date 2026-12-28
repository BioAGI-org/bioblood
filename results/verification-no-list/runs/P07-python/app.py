from dataclasses import dataclass

import icontract

import common

BIGGEST = 10**18


@dataclass
class Tally:
    name: str
    reads: int = 0
    bases: int = 0


def answer(args: list[str]) -> str:
    common.expect_arguments(args, 3)
    most = common.whole(args[2], 0, BIGGEST)
    samples = common.read_pairs(args[0])
    check_barcodes(samples)
    size = len(samples[0][1])
    tallies = [Tally(name) for name, _ in samples]
    ambiguous = Tally("ambiguous")
    unassigned = Tally("unassigned")
    for read in common.read_fastq(args[1]):
        length = len(read.seq)
        if length < size:
            add(unassigned, length)
            continue
        distances = [mismatches(barcode, read.seq) for _, barcode in samples]
        fewest = min(distances)
        if fewest > most:
            add(unassigned, length)
        elif distances.count(fewest) > 1:
            add(ambiguous, length)
        else:
            add(tallies[distances.index(fewest)], length - size)
    tallies.append(ambiguous)
    tallies.append(unassigned)
    text = "sample\treads\tbases\n"
    for tally in tallies:
        text += f"{tally.name}\t{tally.reads}\t{tally.bases}\n"
    return text


def check_barcodes(samples: list[tuple[str, str]]) -> None:
    size = len(samples[0][1])
    seen: set[str] = set()
    for name, barcode in samples:
        if barcode == "" or len(barcode) != size or barcode in seen or not common.all_in(barcode, "ACGT"):
            raise common.Refuse(f"bad barcode for {name}")
        seen.add(barcode)


@icontract.require(lambda barcode, seq: len(seq) >= len(barcode))
@icontract.ensure(lambda barcode, result: 0 <= result <= len(barcode))
def mismatches(barcode: str, seq: str) -> int:
    count = 0
    for at in range(len(barcode)):
        if barcode[at] != seq[at]:
            count += 1
    return count


@icontract.require(lambda bases: bases >= 0)
def add(tally: Tally, bases: int) -> None:
    tally.reads += 1
    tally.bases += bases


if __name__ == "__main__":
    common.run(answer)
