"""Checks of properties V1 to V6 in PROPERTIES.md, against app.py.

Method: an independent reference (written here, not taken from app.py) is run
on every input in a fixed exhaustive set, and on random inputs from hypothesis.
Each property is then checked directly on the program's output.
"""

import itertools
import pathlib

from hypothesis import given, settings
from hypothesis import strategies as st

import app
import common
from common import Record

HERE = pathlib.Path(__file__).resolve().parent
HEADER = "id\tstrand\tstart\tend\tlength\tprotein"
STOPS = frozenset({"TAA", "TAG", "TGA"})
# Standard genetic code; codon order AAA, AAC, AAG, AAT, ACA, ... TTT (A=0, C=1, G=2, T=3).
TABLE = "KNKNTTTTRSRSIIMIQHQHPPPPRRRRLLLLEDEDAAAAGGGGVVVV*Y*YSSSS*CWCLFLF"
BASE_INDEX = {"A": 0, "C": 1, "G": 2, "T": 3}
TOKENS = ["ATG", "TAA", "TAG", "TGA", "NTG", "TAN", "GCC"]


def ref_aa(codon: str) -> str:
    if "N" in codon:
        return "X"
    number = 0
    for base in codon:
        number = number * 4 + BASE_INDEX[base]
    return TABLE[number]


def translate(seq: str) -> str:
    return "".join(ref_aa(seq[i : i + 3]) for i in range(0, len(seq), 3))


def revcomp(seq: str) -> str:
    return seq[::-1].translate(str.maketrans("ACGTN", "TGCAN"))


def ref_strand(text: str) -> list[tuple[int, int, str]]:
    """ORFs on one strand as (start, end, protein), 1-based along `text`."""
    found = []
    n = len(text)
    for frame in range(3):
        codons = [text[i : i + 3] for i in range(frame, n - 2, 3)]
        previous_stop = -1
        for j, codon in enumerate(codons):
            if codon in STOPS:
                first = None
                for k in range(previous_stop + 1, j):
                    if codons[k] == "ATG":
                        first = k
                        break
                if first is not None:
                    protein = translate("".join(codons[first:j]))
                    found.append((frame + 3 * first + 1, frame + 3 * j + 3, protein))
                previous_stop = j
    return found


def ref_orfs(seq: str) -> list[tuple[str, int, int, str]]:
    n = len(seq)
    rows = [("+", s, e, p) for s, e, p in ref_strand(seq)]
    rows += [("-", n - e + 1, n - s + 1, p) for s, e, p in ref_strand(revcomp(seq))]
    return sorted(rows, key=lambda r: (r[1], r[2], r[0]))


def program_rows(seqs: list[str]) -> dict[str, list[tuple[str, int, int, int, str]]]:
    """Run app.answer on records r0, r1, ... and parse the output."""
    records = [Record(id=f"r{i}", seq=s) for i, s in enumerate(seqs)]
    original = common.read_fasta
    def fake_read(path: str, letters: str) -> list[Record]:
        assert letters == "ACGTN", f"program asks for letters {letters!r}"
        return records

    common.read_fasta = fake_read
    try:
        text = app.answer(["unused.fasta", "1"])
    finally:
        common.read_fasta = original
    lines = text.split("\n")
    assert text.endswith("\n") and lines[0] == HEADER, "bad header or ending"
    rows: dict[str, list[tuple[str, int, int, int, str]]] = {f"r{i}": [] for i in range(len(seqs))}
    for line in lines[1:-1]:
        cols = line.split("\t")
        assert len(cols) == 6, f"not 6 columns: {line!r}"
        rows[cols[0]].append((cols[1], int(cols[2]), int(cols[3]), int(cols[4]), cols[5]))
    return rows


def check_all(seqs: list[str]) -> None:
    rows = program_rows(seqs)
    rc_rows = program_rows([revcomp(s) for s in seqs])
    for i, s in enumerate(seqs):
        n = len(s)
        got = rows[f"r{i}"]
        where = f"input {s!r}"
        assert [(st, a, b, p) for st, a, b, _, p in got] == ref_orfs(s), f"reference mismatch: {where}"
        for st, start, end, length, protein in got:
            # V1: starts with M, no stop letter.
            assert protein[:1] == "M" and "*" not in protein, f"V1 fails: {where} {protein}"
            # V2: span is 3 * (length + 1), and length counts the protein letters.
            assert end - start + 1 == 3 * (length + 1), f"V2 span fails: {where} {start} {end} {length}"
            assert length == len(protein), f"V2 length fails: {where} {length} {protein}"
            # V3: the letters at start..end (reverse complemented for -) give the protein.
            assert 1 <= start < end <= n, f"V3 range fails: {where} {start} {end}"
            piece = s[start - 1 : end]
            if st == "-":
                piece = revcomp(piece)
            assert piece[:3] == "ATG", f"V3 start codon fails: {where} {start} {end} {st}"
            assert piece[-3:] in STOPS, f"V3 stop codon fails: {where} {start} {end} {st}"
            assert translate(piece[:-3]) == protein, f"V3 translation fails: {where} {start} {end} {st}"
            # V4: walking back on the same strand in this frame, a stop or the sequence start
            # comes before any other ATG.
            text = s if st == "+" else revcomp(s)
            first = start if st == "+" else n - end + 1
            back = first - 1 - 3
            while back >= 0:
                codon = text[back : back + 3]
                if codon in STOPS:
                    break
                assert codon != "ATG", f"V4 fails: {where} {st} {start} {end}, ATG at {back + 1}"
                back -= 3
        # V5: reverse complement gives the same proteins, strands swapped, positions mirrored.
        mirrored = sorted(
            ("-" if st == "+" else "+", n - end + 1, n - start + 1, length, protein)
            for st, start, end, length, protein in got
        )
        assert mirrored == sorted(rc_rows[f"r{i}"]), f"V5 fails: {where}"
        # V6: order by start, then end, then + before -.
        keys = [(start, end, st == "-") for st, start, end, _, _ in got]
        assert keys == sorted(keys), f"V6 order fails: {where}"


def exhaustive_inputs() -> list[str]:
    seqs = []
    for k in range(1, 8):
        seqs += ["".join(p) for p in itertools.product("ACGTN", repeat=k)]
    for prefix in ["", "G", "GC"]:
        for k in range(0, 6):
            for combo in itertools.product(TOKENS, repeat=k):
                seqs.append(prefix + "".join(combo))
    return seqs


def test_exhaustive_small_inputs() -> None:
    """Every sequence of 1 to 7 letters from ACGTN, and every run of up to 5 codon tokens
    (with 0, 1 or 2 leading letters, to shift the frame)."""
    check_all(exhaustive_inputs())


@settings(max_examples=300, deadline=None, database=None)
@given(st.lists(st.text(alphabet="ACGTN", min_size=1, max_size=120), min_size=1, max_size=4))
def test_random_sequences(seqs: list[str]) -> None:
    check_all(seqs)


@settings(max_examples=300, deadline=None, database=None)
@given(st.lists(st.sampled_from(TOKENS + ["A", "C", "G", "T"]), max_size=40))
def test_random_codon_runs(tokens: list[str]) -> None:
    check_all(["".join(tokens)])


def test_example_output() -> None:
    expected = (HERE / "example" / "expected.txt").read_text(encoding="utf-8")
    assert app.answer([str(HERE / "example" / "genome.fasta"), "3"]) == expected
