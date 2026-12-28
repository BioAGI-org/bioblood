"""Reading input and refusing it, shared by all ten programs."""

import sys
from collections.abc import Callable
from dataclasses import dataclass


class Refuse(Exception):
    """The input is not valid."""


@dataclass
class Record:
    id: str
    seq: str


@dataclass
class Read:
    seq: str
    quality: list[int]


def run(answer: Callable[[list[str]], str]) -> None:
    try:
        text = answer(sys.argv[1:])
    except (Refuse, OSError, UnicodeDecodeError) as problem:
        sys.exit(f"refused: {problem}")
    sys.stdout.write(text)


def expect_arguments(args: list[str], count: int) -> None:
    if len(args) != count:
        raise Refuse(f"expected {count} arguments")


def read_lines(path: str) -> list[str]:
    with open(path, encoding="utf-8", newline="") as file:
        lines = file.read().replace("\r\n", "\n").split("\n")
    if lines[-1] == "":
        lines.pop()
    return lines


def whole(text: str, low: int, high: int) -> int:
    if text == "" or not all_in(text, "0123456789") or len(text) > 18:
        raise Refuse(f"not a whole number: {text}")
    value = int(text)
    if value < low or value > high:
        raise Refuse(f"out of range: {text}")
    return value


def all_in(text: str, letters: str) -> bool:
    for letter in text:
        if letter not in letters:
            return False
    return True


def first_word(text: str) -> str:
    end = 0
    while end < len(text) and text[end] != " " and text[end] != "\t":
        end += 1
    return text[:end]


def read_fasta(path: str, letters: str) -> list[Record]:
    records: list[Record] = []
    for line in read_lines(path):
        if line == "":
            continue
        if line[0] == ">":
            records.append(Record(id=first_word(line[1:]), seq=""))
        elif not records:
            raise Refuse("text before the first record")
        else:
            records[-1].seq += line.upper()
    if not records:
        raise Refuse("no records")
    seen: set[str] = set()
    for record in records:
        if record.id == "" or record.seq == "":
            raise Refuse("a record with no id or no sequence")
        if record.id in seen:
            raise Refuse(f"repeated id: {record.id}")
        if not all_in(record.seq, letters):
            raise Refuse(f"bad letter in {record.id}")
        seen.add(record.id)
    return records


def read_fastq(path: str) -> list[Read]:
    lines = read_lines(path)
    if lines and lines[-1] == "":
        lines.pop()
    if not lines or len(lines) % 4 != 0:
        raise Refuse("no reads, or a read is cut short")
    reads: list[Read] = []
    for at in range(0, len(lines), 4):
        name, seq, plus, quality = lines[at], lines[at + 1].upper(), lines[at + 2], lines[at + 3]
        if not name.startswith("@") or not plus.startswith("+"):
            raise Refuse("a read must have @ and + lines")
        if seq == "" or len(seq) != len(quality) or not all_in(seq, "ACGTN"):
            raise Refuse(f"bad sequence in {name}")
        numbers: list[int] = []
        for letter in quality:
            if letter < "!" or letter > "~":
                raise Refuse(f"bad quality in {name}")
            numbers.append(ord(letter) - 33)
        reads.append(Read(seq=seq, quality=numbers))
    return reads


def read_pairs(path: str) -> list[tuple[str, str]]:
    """Lines of a name, a tab and some letters."""
    pairs: list[tuple[str, str]] = []
    seen: set[str] = set()
    for line in read_lines(path):
        if line == "":
            continue
        columns = line.split("\t")
        if len(columns) != 2 or columns[0] == "" or columns[0] in seen:
            raise Refuse(f"bad line: {line}")
        seen.add(columns[0])
        pairs.append((columns[0], columns[1].upper()))
    if not pairs:
        raise Refuse("nothing in the file")
    return pairs


def count_of(text: str, letters: str) -> int:
    count = 0
    for letter in text:
        if letter in letters:
            count += 1
    return count


def fixed(value: float, places: int) -> str:
    """A number with this many decimals, and no minus sign on zero."""
    text = f"{value:.{places}f}"
    if text.startswith("-") and all_in(text, "-0."):
        return text[1:]
    return text


def reverse_complement(seq: str) -> str:
    """Handles the ambiguity codes too."""
    letters, partners = "ACGTRYSWKMBDHVN", "TGCAYRSWMKVHDBN"
    result = ""
    for letter in reversed(seq):
        result += partners[letters.index(letter)]
    return result


STANDARD = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"


def codon_number(codon: str) -> int | None:
    """The place of a codon in TTT, TTC, TTA, TTG, TCT, ... or None if it has another letter."""
    number = 0
    for letter in codon:
        if letter not in "TCAG":
            return None
        number = number * 4 + "TCAG".index(letter)
    return number


def translate_codon(codon: str) -> str:
    number = codon_number(codon)
    if number is None:
        return "X"
    return STANDARD[number]
