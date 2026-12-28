from dataclasses import dataclass

import icontract

import common

BIGGEST = 10**18
LETTERS = "ARNDCQEGHILKMFPSTWYVBZX*"
BLOSUM62 = [
    [4, -1, -2, -2, 0, -1, -1, 0, -2, -1, -1, -1, -1, -2, -1, 1, 0, -3, -2, 0, -2, -1, 0, -4],
    [-1, 5, 0, -2, -3, 1, 0, -2, 0, -3, -2, 2, -1, -3, -2, -1, -1, -3, -2, -3, -1, 0, -1, -4],
    [-2, 0, 6, 1, -3, 0, 0, 0, 1, -3, -3, 0, -2, -3, -2, 1, 0, -4, -2, -3, 3, 0, -1, -4],
    [-2, -2, 1, 6, -3, 0, 2, -1, -1, -3, -4, -1, -3, -3, -1, 0, -1, -4, -3, -3, 4, 1, -1, -4],
    [0, -3, -3, -3, 9, -3, -4, -3, -3, -1, -1, -3, -1, -2, -3, -1, -1, -2, -2, -1, -3, -3, -2, -4],
    [-1, 1, 0, 0, -3, 5, 2, -2, 0, -3, -2, 1, 0, -3, -1, 0, -1, -2, -1, -2, 0, 3, -1, -4],
    [-1, 0, 0, 2, -4, 2, 5, -2, 0, -3, -3, 1, -2, -3, -1, 0, -1, -3, -2, -2, 1, 4, -1, -4],
    [0, -2, 0, -1, -3, -2, -2, 6, -2, -4, -4, -2, -3, -3, -2, 0, -2, -2, -3, -3, -1, -2, -1, -4],
    [-2, 0, 1, -1, -3, 0, 0, -2, 8, -3, -3, -1, -2, -1, -2, -1, -2, -2, 2, -3, 0, 0, -1, -4],
    [-1, -3, -3, -3, -1, -3, -3, -4, -3, 4, 2, -3, 1, 0, -3, -2, -1, -3, -1, 3, -3, -3, -1, -4],
    [-1, -2, -3, -4, -1, -2, -3, -4, -3, 2, 4, -2, 2, 0, -3, -2, -1, -2, -1, 1, -4, -3, -1, -4],
    [-1, 2, 0, -1, -3, 1, 1, -2, -1, -3, -2, 5, -1, -3, -1, 0, -1, -3, -2, -2, 0, 1, -1, -4],
    [-1, -1, -2, -3, -1, 0, -2, -3, -2, 1, 2, -1, 5, 0, -2, -1, -1, -1, -1, 1, -3, -1, -1, -4],
    [-2, -3, -3, -3, -2, -3, -3, -3, -1, 0, 0, -3, 0, 6, -4, -2, -2, 1, 3, -1, -3, -3, -1, -4],
    [-1, -2, -2, -1, -3, -1, -1, -2, -2, -3, -3, -1, -2, -4, 7, -1, -1, -4, -3, -2, -2, -1, -2, -4],
    [1, -1, 1, 0, -1, 0, 0, 0, -1, -2, -2, 0, -1, -2, -1, 4, 1, -3, -2, -2, 0, 0, 0, -4],
    [0, -1, 0, -1, -1, -1, -1, -2, -2, -1, -1, -1, -1, -2, -1, 1, 5, -2, -2, 0, -1, -1, 0, -4],
    [-3, -3, -4, -4, -2, -2, -3, -2, -2, -3, -2, -3, -1, 1, -4, -3, -2, 11, 2, -3, -4, -3, -2, -4],
    [-2, -2, -2, -3, -2, -1, -2, -3, 2, -1, -1, -2, -1, 3, -3, -2, -2, 2, 7, -1, -3, -2, -1, -4],
    [0, -3, -3, -3, -1, -2, -2, -3, -3, 3, 1, -2, 1, -1, -2, -2, 0, -3, -1, 4, -3, -2, -1, -4],
    [-2, -1, 3, 4, -3, 0, 1, -1, 0, -3, -4, 0, -3, -3, -2, 0, -1, -4, -3, -3, 4, 1, -1, -4],
    [-1, 0, 0, 1, -3, 3, 4, -2, 0, -3, -3, 1, -1, -3, -1, 0, -1, -3, -2, -2, 1, 4, -1, -4],
    [0, -1, -1, -1, -2, -1, -1, -1, -1, -1, -1, -1, -1, -1, -2, 0, 0, -2, -1, -1, -1, -1, -1, -4],
    [-4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, 1],
]


@dataclass
class Hit:
    id: str
    score: int


@icontract.ensure(lambda result: result.startswith("rank\tid\tscore\n"))
def answer(args: list[str]) -> str:
    common.expect_arguments(args, 3)
    top = common.whole(args[2], 1, BIGGEST)
    queries = common.read_fasta(args[0], LETTERS + "UO")
    database = common.read_fasta(args[1], LETTERS + "UO")
    if len(queries) != 1:
        raise common.Refuse("the query file must have one record")
    query = encode(queries[0].seq)
    hits: list[Hit] = []
    for record in database:
        score = best_score(query, encode(record.seq))
        if score > 0:
            hits.append(Hit(id=record.id, score=score))
    hits.sort(key=lambda hit: -hit.score)
    text = "rank\tid\tscore\n"
    for place in range(min(top, len(hits))):
        text += f"{place + 1}\t{hits[place].id}\t{hits[place].score}\n"
    return text


@icontract.ensure(lambda seq, result: len(result) == len(seq) and all(0 <= number < len(LETTERS) for number in result))
def encode(seq: str) -> list[int]:
    """Each letter as its row in the matrix. U and O count as X."""
    numbers: list[int] = []
    for letter in seq:
        if letter == "U" or letter == "O":
            letter = "X"
        numbers.append(LETTERS.index(letter))
    return numbers


@icontract.ensure(lambda result: result >= 0)
def best_score(query: list[int], target: list[int]) -> int:
    """Smith-Waterman, with 11 for the first letter of a gap and 1 for each after."""
    best = 0
    ends = [0] * (len(target) + 1)
    gaps_down = [-1000000] * (len(target) + 1)
    for letter in query:
        scores = BLOSUM62[letter]
        diagonal = 0
        gap_across = -1000000
        for j in range(1, len(target) + 1):
            gap_across = max(gap_across - 1, ends[j - 1] - 11)
            gaps_down[j] = max(gaps_down[j] - 1, ends[j] - 11)
            score = max(diagonal + scores[target[j - 1]], 0)
            score = max(score, max(gap_across, gaps_down[j]))
            diagonal = ends[j]
            ends[j] = score
            best = max(best, score)
    return best


if __name__ == "__main__":
    common.run(answer)
