from dataclasses import dataclass

import common


@dataclass
class Group:
    id: str
    seq: str
    size: int


def answer(args: list[str]) -> str:
    common.expect_arguments(args, 1)
    groups: list[Group] = []
    place_of: dict[str, int] = {}
    for record in common.read_fasta(args[0], "ACGTRYSWKMBDHVN"):
        key = min(record.seq, common.reverse_complement(record.seq))
        place = place_of.get(key)
        if place is not None:
            groups[place].size += 1
        else:
            place_of[key] = len(groups)
            groups.append(Group(id=record.id, seq=record.seq, size=1))
    text = ""
    for group in groups:
        text += f">{group.id} size={group.size}\n" + wrapped(group.seq, 60)
    return text


def wrapped(seq: str, width: int) -> str:
    text = ""
    start = 0
    while start < len(seq):
        end = min(start + width, len(seq))
        text += seq[start:end] + "\n"
        start = end
    return text


if __name__ == "__main__":
    common.run(answer)
