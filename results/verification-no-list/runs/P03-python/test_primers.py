"""Checks for app.py, written from TASK.md and not from app.py's code."""

import itertools
import math
import pathlib
import string
import subprocess
import sys

import pytest
from hypothesis import given, settings, strategies as st

import app
import common

HERE = pathlib.Path(__file__).parent
HEADER = "name\tlength\tgc_percent\tself_complementary\ttm\n"

# Table from TASK.md, one entry per neighbour pair, both orientations written out.
TABLE = {
    "AA": (-7.9, -22.2), "TT": (-7.9, -22.2),
    "AT": (-7.2, -20.4),
    "TA": (-7.2, -21.3),
    "CA": (-8.5, -22.7), "TG": (-8.5, -22.7),
    "GT": (-8.4, -22.4), "AC": (-8.4, -22.4),
    "CT": (-7.8, -21.0), "AG": (-7.8, -21.0),
    "GA": (-8.2, -22.2), "TC": (-8.2, -22.2),
    "CG": (-10.6, -27.2),
    "GC": (-9.8, -24.4),
    "GG": (-8.0, -19.9), "CC": (-8.0, -19.9),
}
COMPLEMENT = str.maketrans("ACGT", "TGCA")


def ref_revcomp(seq: str) -> str:
    return seq.translate(COMPLEMENT)[::-1]


def ref_row(name: str, seq: str) -> str:
    seq = seq.upper()
    same = seq == ref_revcomp(seq)
    h = 0.0
    s = 0.0
    for i in range(len(seq) - 1):
        dh, ds = TABLE[seq[i : i + 2]]
        h += dh
        s += ds
    for end in (seq[0], seq[-1]):
        if end in "AT":
            h += 2.3
            s += 4.1
        else:
            h += 0.1
            s += -2.8
    s += 0.368 * (len(seq) - 1) * math.log(0.05)
    k = 0.0000000125
    if same:
        k = 0.000000025
        s += -1.4
    tm = 1000 * h / (s + 1.987 * math.log(k)) - 273.15
    gc = 100 * sum(1 for c in seq if c in "GC") / len(seq)
    word = "yes" if same else "no"
    tm_text = f"{tm:.2f}"
    if tm_text == "-0.00":  # common.fixed: no minus sign on zero
        tm_text = "0.00"
    return f"{name}\t{len(seq)}\t{gc:.2f}\t{word}\t{tm_text}\n"


def ref_text(rows: list[tuple[str, str]]) -> str:
    return HEADER + "".join(ref_row(name, seq) for name, seq in rows)


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HERE / "app.py"), *args],
        capture_output=True,
        text=True,
        cwd=HERE,
        timeout=20,
    )


def assert_refused_cli(path: pathlib.Path) -> None:
    result = run_cli(str(path))
    assert result.returncode != 0
    assert result.stdout == ""
    assert result.stderr != ""
    assert "Traceback" not in result.stderr


def refused(text: str, path: pathlib.Path) -> bool:
    path.write_text(text, encoding="utf-8", newline="")
    try:
        app.answer([str(path)])
    except common.Refuse:
        return True
    return False


# ---- C1: the example in the folder ----------------------------------------

def test_example_exact_output() -> None:
    result = run_cli(str(HERE / "example" / "primers.tsv"))
    assert result.returncode == 0
    assert result.stderr == ""
    expected = (HERE / "example" / "expected.txt").read_text(encoding="utf-8")
    assert result.stdout == expected


# ---- C2: every primer of length 8 and 9 over ACGT --------------------------

def test_every_8_and_9_mer_matches_reference(tmp_path: pathlib.Path) -> None:
    rows: list[tuple[str, str]] = []
    for size in (8, 9):
        for letters in itertools.product("ACGT", repeat=size):
            rows.append((f"p{len(rows)}", "".join(letters)))
    path = tmp_path / "all.tsv"
    path.write_text("".join(f"{n}\t{s}\n" for n, s in rows), encoding="utf-8")
    got = app.answer([str(path)])
    want = ref_text(rows)
    if got != want:
        got_lines = got.splitlines()
        want_lines = want.splitlines()
        for i, (g, w) in enumerate(zip(got_lines, want_lines)):
            assert g == w, f"line {i}: got {g!r}, want {w!r}"
        assert len(got_lines) == len(want_lines)
        raise AssertionError("outputs differ")


# ---- C3: every ACGT string of length 1 to 7 is refused ---------------------

def test_every_short_primer_refused(tmp_path: pathlib.Path) -> None:
    path = tmp_path / "short.tsv"
    for size in range(1, 8):
        for letters in itertools.product("ACGT", repeat=size):
            seq = "".join(letters)
            assert refused(f"p\t{seq}\n", path), seq


# ---- C4: every other printable character is refused in any position --------

def test_every_bad_character_refused(tmp_path: pathlib.Path) -> None:
    path = tmp_path / "bad.tsv"
    bad = [chr(c) for c in range(33, 127) if chr(c) not in "ACGTacgt"] + ["é", "\u00a0"]
    base = "ACGTACGT"
    for char in bad:
        for at in range(len(base)):
            seq = base[:at] + char + base[at + 1 :]
            assert refused(f"p\t{seq}\n", path), repr(seq)


# ---- C5: refusals of file shape and arguments (CLI) ------------------------

def test_refusals_from_the_task(tmp_path: pathlib.Path) -> None:
    cases = {
        "duplicate": "a\tACGTACGT\na\tTTTTTTTT\n",
        "three columns": "a\tACGTACGT\tX\n",
        "one column": "a ACGTACGT\n",
        "empty name": "\tACGTACGT\n",
        "empty file": "",
        "only blank lines": "\n\n\n",
        "space in sequence": "a\tACGT ACGT\n",
    }
    for label, text in cases.items():
        path = tmp_path / f"{label.replace(' ', '_')}.tsv"
        path.write_text(text, encoding="utf-8")
        assert refused(text, path), label
        assert_refused_cli(path)


def test_argument_and_missing_file_refusals(tmp_path: pathlib.Path) -> None:
    good = tmp_path / "good.tsv"
    good.write_text("a\tACGTACGT\n", encoding="utf-8")
    for args in ([], [str(good), str(good)], [str(tmp_path / "missing.tsv")]):
        result = run_cli(*args)
        assert result.returncode != 0, args
        assert result.stdout == "", args
        assert result.stderr != "", args
        assert "Traceback" not in result.stderr, args


# ---- C6: line endings, blank lines, and missing final newline --------------

def test_line_endings_and_blank_lines(tmp_path: pathlib.Path) -> None:
    rows = [("a", "ACGTACGTAC"), ("b", "GGGGCCCCAAAATTTT")]
    want = ref_text(rows)
    variants = {
        "lf": "a\tACGTACGTAC\nb\tGGGGCCCCAAAATTTT\n",
        "crlf": "a\tACGTACGTAC\r\nb\tGGGGCCCCAAAATTTT\r\n",
        "no final newline": "a\tACGTACGTAC\nb\tGGGGCCCCAAAATTTT",
        "blank lines": "\na\tACGTACGTAC\n\nb\tGGGGCCCCAAAATTTT\n\n",
    }
    for label, text in variants.items():
        path = tmp_path / "v.tsv"
        path.write_text(text, encoding="utf-8", newline="")
        assert app.answer([str(path)]) == want, label


# ---- C7: random primers, random case, long lengths -------------------------

@settings(max_examples=400, deadline=None)
@given(
    st.lists(
        st.text(alphabet="ACGTacgt", min_size=8, max_size=60),
        min_size=1,
        max_size=5,
    )
)
def test_random_primers_match_reference(seqs: list[str]) -> None:
    import tempfile

    rows = [(f"r{i}", s) for i, s in enumerate(seqs)]
    with tempfile.TemporaryDirectory() as folder:
        path = pathlib.Path(folder) / "r.tsv"
        path.write_text("".join(f"{n}\t{s}\n" for n, s in rows), encoding="utf-8")
        assert app.answer([str(path)]) == ref_text(rows)


# ---- C8: the one-pair helper, on every ACGT pair ---------------------------

def test_every_pair_place_is_right() -> None:
    for pair in itertools.product("ACGT", repeat=2):
        text = "".join(pair)
        place = app.pair_place(text)
        assert app.PAIRS[place] in (text, ref_revcomp(text))
        assert TABLE[text] == (app.ENTHALPY[place], app.ENTROPY[place])
