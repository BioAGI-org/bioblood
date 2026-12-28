"""Checks for properties V1 to V6 of P07 (see PROPERTIES.md).

Bounded part: every barcode set of length 1 (up to 4 samples) and length 2 (up to 2 samples),
every MAX_MISMATCHES from 0 to 3, every single read of length 1 to 3 over ACGTN, and every
pair of reads of length 1 to 2 over ACGTN. The program's logic runs on these in memory.

Sample part: random barcode and FASTQ files written to disk, read through the real parsers.
"""

import itertools
import tempfile
from pathlib import Path

from hypothesis import given, settings, strategies as st

import app
import common

BAR_LETTERS = "ACGT"
READ_LETTERS = "ACGTN"
MAXES = range(4)
HEADER = ["sample", "reads", "bases"]


def seqs(alphabet: str, low: int, high: int) -> list[str]:
    out: list[str] = []
    for n in range(low, high + 1):
        out.extend("".join(t) for t in itertools.product(alphabet, repeat=n))
    return out


def barcode_sets() -> list[list[tuple[str, str]]]:
    sets: list[list[tuple[str, str]]] = []
    for length, most_samples in ((1, 4), (2, 2)):
        words = seqs(BAR_LETTERS, length, length)
        for k in range(1, most_samples + 1):
            for combo in itertools.combinations(words, k):
                sets.append([("n" + bc, bc) for bc in combo])
    return sets


def oracle(pairs: list[tuple[str, str]], reads: list[str], most: int) -> list[tuple[str, int, int]]:
    """The rules written out again, from the task, for comparison."""
    size = len(pairs[0][1])
    table = {name: [0, 0] for name, _ in pairs}
    ambiguous = [0, 0]
    unassigned = [0, 0]
    for seq in reads:
        length = len(seq)
        if length < size:
            unassigned[0] += 1
            unassigned[1] += length
            continue
        dists = [sum(1 for x, y in zip(bc, seq) if x != y) for _, bc in pairs]
        best = min(dists)
        if best > most:
            target, bases = unassigned, length
        elif dists.count(best) > 1:
            target, bases = ambiguous, length
        else:
            target, bases = table[pairs[dists.index(best)][0]], length - size
        target[0] += 1
        target[1] += bases
    rows = [(name, table[name][0], table[name][1]) for name, _ in pairs]
    rows.append(("ambiguous", ambiguous[0], ambiguous[1]))
    rows.append(("unassigned", unassigned[0], unassigned[1]))
    return rows


def parse(text: str) -> list[tuple[str, int, int]]:
    assert text.endswith("\n") and "\r" not in text, repr(text)
    lines = text[:-1].split("\n")
    assert lines[0].split("\t") == HEADER, lines[0]
    rows = []
    for line in lines[1:]:
        columns = line.split("\t")
        assert len(columns) == 3, line
        rows.append((columns[0], int(columns[1]), int(columns[2])))
    return rows


def run_in_memory(pairs: list[tuple[str, str]], reads: list[str], most: int) -> list[tuple[str, int, int]]:
    saved = common.read_pairs, common.read_fastq
    common.read_pairs = lambda path: list(pairs)  # type: ignore[assignment]
    common.read_fastq = lambda path: [common.Read(seq=s, quality=[]) for s in reads]  # type: ignore[assignment]
    try:
        text = app.answer(["barcodes", "reads", str(most)])
    finally:
        common.read_pairs, common.read_fastq = saved
    return parse(text)


def check_properties(pairs: list[tuple[str, str]], reads: list[str], most: int,
                     rows: list[tuple[str, int, int]]) -> None:
    size = len(pairs[0][1])
    assert rows == oracle(pairs, reads, most), (pairs, reads, most, rows)
    # V1: the reads column adds up to the number of reads.
    assert sum(r for _, r, _ in rows) == len(reads)
    # V2: bases plus barcode length per sample read adds up to all bases.
    sample_reads = sum(r for name, r, _ in rows if name not in ("ambiguous", "unassigned"))
    assert sum(b for _, _, b in rows) + size * sample_reads == sum(len(s) for s in reads)
    # V4: with MAX 0, each sample gets exactly the reads that begin with its barcode.
    if most == 0:
        for name, bc in pairs:
            mine = [s for s in reads if s.startswith(bc)]
            got = [(r, b) for n, r, b in rows if n == name][0]
            assert got == (len(mine), sum(len(s) - size for s in mine)), (name, got)


def test_v3_mismatches() -> None:
    for bc in seqs(BAR_LETTERS, 1, 3):
        for seq in seqs(READ_LETTERS, len(bc), 3):
            m = app.mismatches(bc, seq)
            assert 0 <= m <= len(bc), (bc, seq, m)
            assert (m == 0) == seq.startswith(bc), (bc, seq, m)
            assert m == sum(1 for x, y in zip(bc, seq) if x != y), (bc, seq, m)


def test_bounded_inputs() -> None:
    single_reads = seqs(READ_LETTERS, 1, 3)
    pair_reads = seqs(READ_LETTERS, 1, 2)
    for pairs in barcode_sets():
        for reads in [[s] for s in single_reads] + [[a, b] for a, b in itertools.product(pair_reads, repeat=2)]:
            unassigned_by_max = []
            for most in MAXES:
                rows = run_in_memory(pairs, reads, most)
                check_properties(pairs, reads, most, rows)
                unassigned_by_max.append(rows[-1][1])
            # V5: raising MAX never raises the number of unassigned reads.
            assert all(b <= a for a, b in zip(unassigned_by_max, unassigned_by_max[1:])), (pairs, reads)


def test_v6_order_on_all_reads() -> None:
    reads = seqs(READ_LETTERS, 1, 3)
    for pairs in barcode_sets():
        for most in MAXES:
            original = run_in_memory(pairs, reads, most)
            # V6: reordering the barcode lines reorders only the sample lines.
            by_name = {row[0]: row for row in original[:-2]}
            for order in itertools.permutations(pairs):
                shuffled = run_in_memory(list(order), reads, most)
                expected = [by_name[name] for name, _ in order] + original[-2:]
                assert shuffled == expected, (order, most)



@settings(max_examples=300, deadline=None)
@given(
    width=st.integers(1, 3),
    barcodes=st.lists(st.text(alphabet="ACGTacgt", min_size=3, max_size=3), min_size=1, max_size=4, unique_by=str.upper),
    reads=st.lists(st.text(alphabet="ACGTNacgtn", min_size=1, max_size=7), min_size=1, max_size=25),
    most=st.integers(0, 4),
    crlf=st.booleans(),
)
def test_sample_files(width: int, barcodes: list[str], reads: list[str], most: int, crlf: bool) -> None:
    """Real files through the real parsers, with random case, N, lengths and line endings."""
    codes = [b[:width] for b in barcodes]
    if len({c.upper() for c in codes}) != len(codes):
        return
    pairs = [("s" + str(i), c.upper()) for i, c in enumerate(codes)]
    eol = "\r\n" if crlf else "\n"
    with tempfile.TemporaryDirectory() as folder:
        bpath = Path(folder, "barcodes.tsv")
        rpath = Path(folder, "reads.fastq")
        bpath.write_bytes("".join(f"{n}\t{c}{eol}" for n, c in pairs).encode())
        rpath.write_bytes("".join(f"@r{i}{eol}{s}{eol}+{eol}{'I' * len(s)}{eol}" for i, s in enumerate(reads)).encode())
        rows = parse(app.answer([str(bpath), str(rpath), str(most)]))
    check_properties(pairs, [s.upper() for s in reads], most, rows)
