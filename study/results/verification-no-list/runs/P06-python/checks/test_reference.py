"""Checks of app.py against a reference written from TASK.md, not from app.py."""

import itertools
import re
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import pytest
from hypothesis import given, settings, strategies as st

import app
import common

FOLDER = Path(__file__).resolve().parent.parent
SCRATCH = Path(__file__).resolve().parent / "scratch.fasta"
HEADER = "id\tlength\tweight\tgravy\taromaticity\textinction"
AMINO = "ACDEFGHIKLMNPQRSTVWY"

# Weight and hydropathy copied from the TASK.md table, as text.
TABLE = {
    "A": ("89.0932", "1.8"), "C": ("121.1582", "2.5"), "D": ("133.1027", "-3.5"),
    "E": ("147.1293", "-3.5"), "F": ("165.1891", "2.8"), "G": ("75.0666", "-0.4"),
    "H": ("155.1546", "-3.2"), "I": ("131.1729", "4.5"), "K": ("146.1876", "-3.9"),
    "L": ("131.1729", "3.8"), "M": ("149.2113", "1.9"), "N": ("132.1179", "-3.5"),
    "P": ("115.1305", "-1.6"), "Q": ("146.1445", "-3.5"), "R": ("174.201", "-4.5"),
    "S": ("105.0926", "-0.8"), "T": ("119.1192", "-0.7"), "V": ("117.1463", "4.2"),
    "W": ("204.2252", "-0.9"), "Y": ("181.1885", "-1.3"),
}


def write_file(text: str) -> str:
    SCRATCH.write_text(text, encoding="utf-8", newline="")
    return str(SCRATCH)


def rounds_to(printed: str, exact: Decimal, places: int) -> bool:
    """Printed with exactly `places` decimals, no minus on zero, and within half a unit of the exact value.

    The task gives no tie rule, and float arithmetic can land on either side of an exact tie.
    """
    if not re.fullmatch(r"-?\d+\.\d{%d}" % places, printed):
        return False
    value = Decimal(printed)
    if value == 0 and printed.startswith("-"):
        return False
    return abs(value - exact) <= Decimal(1).scaleb(-places) / 2 + Decimal("1e-9")


def reference_row(pid: str, seq: str):
    s = seq.upper()
    if s.endswith("*"):
        s = s[:-1]
    n = len(s)
    weight = sum((Decimal(TABLE[c][0]) for c in s), Decimal(0)) - Decimal("18.0153") * (n - 1)
    gravy = sum((Decimal(TABLE[c][1]) for c in s), Decimal(0)) / n
    aromatic = Decimal(sum(c in "FWY" for c in s)) / n
    extinction = 1490 * s.count("Y") + 5500 * s.count("W") + 125 * (s.count("C") // 2)
    return pid, n, weight, gravy, aromatic, extinction


def check_output(text: str, rows) -> None:
    assert text.endswith("\n")
    lines = text[:-1].split("\n")
    assert lines[0] == HEADER
    assert len(lines) == len(rows) + 1
    for line, (pid, n, weight, gravy, aromatic, ext) in zip(lines[1:], rows):
        cols = line.split("\t")
        assert len(cols) == 6, line
        assert cols[0] == pid, line
        assert cols[1] == str(n), line
        assert rounds_to(cols[2], weight, 2), line
        assert rounds_to(cols[3], gravy, 4), line
        assert rounds_to(cols[4], aromatic, 4), line
        assert cols[5] == str(ext), line


def valid_protein(seq: str) -> bool:
    s = seq.upper()
    body = s[:-1] if s.endswith("*") else s
    return body != "" and all(c in AMINO for c in body)


def reference_parse(text: str):
    """Returns (id, sequence) pairs, or None if the file must be refused."""
    lines = text.replace("\r\n", "\n").split("\n")
    if lines[-1] == "":
        lines.pop()
    records = []
    for line in lines:
        if line == "":
            continue
        if line.startswith(">"):
            records.append([re.split(r"[ \t]", line[1:], maxsplit=1)[0], ""])
        elif not records:
            return None
        else:
            records[-1][1] += line.upper()
    if not records:
        return None
    ids = [r[0] for r in records]
    if len(set(ids)) != len(ids):
        return None
    for pid, seq in records:
        if pid == "" or not valid_protein(seq):
            return None
    return [(pid, seq) for pid, seq in records]


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "app.py", *args], cwd=FOLDER, capture_output=True, text=True)


def test_tables_equal_task_table():
    assert app.LETTERS == AMINO
    assert app.WEIGHTS == [float(TABLE[c][0]) for c in AMINO]
    assert app.HYDROPATHY == [float(TABLE[c][1]) for c in AMINO]


def test_example_from_folder():
    r = run_cli(str(FOLDER / "example" / "proteins.fasta"))
    assert r.returncode == 0
    assert r.stdout == (FOLDER / "example" / "expected.txt").read_text(encoding="utf-8")


def test_every_protein_of_length_1_to_4_matches_reference():
    proteins = ["".join(p) for n in range(1, 5) for p in itertools.product(AMINO, repeat=n)]
    text = "".join(f">p{i}\n{seq}\n" for i, seq in enumerate(proteins))
    out = app.answer([write_file(text)])
    rows = [reference_row(f"p{i}", seq) for i, seq in enumerate(proteins)]
    check_output(out, rows)


REFUSAL_ALPHABET = AMINO + AMINO.lower() + "*B-X1 "


def test_every_sequence_of_length_0_to_2_accepted_or_refused_correctly():
    seqs = [""] + ["".join(p) for n in (1, 2) for p in itertools.product(REFUSAL_ALPHABET, repeat=n)]
    for seq in seqs:
        body = f"{seq}\n" if seq else ""
        path = write_file(f">x\n{body}")
        if valid_protein(seq):
            check_output(app.answer([path]), [reference_row("x", seq)])
        else:
            with pytest.raises(common.Refuse):
                app.answer([path])


LINE = st.one_of(
    st.text(alphabet=" \t>x", max_size=5).map(lambda s: ">" + s),
    st.text(alphabet=AMINO + AMINO.lower() + "*-B ", max_size=6),
    st.just(""),
)


@settings(max_examples=800, deadline=None, database=None)
@given(
    lines=st.lists(LINE, max_size=8),
    eols=st.lists(st.sampled_from(["\n", "\r\n"]), min_size=8, max_size=8),
    final_eol=st.booleans(),
)
def test_random_fasta_files(lines, eols, final_eol):
    text = "".join(line + eol for line, eol in zip(lines, eols))
    if not final_eol and lines:
        text = text[: len(text) - len(eols[len(lines) - 1])]
    expected = reference_parse(text)
    path = write_file(text)
    if expected is None:
        with pytest.raises(common.Refuse):
            app.answer([path])
    else:
        check_output(app.answer([path]), [reference_row(pid, seq) for pid, seq in expected])


BAD_FILES = [
    "", "\n", ">\n", "junk\n>a\nMK\n", ">\nMK\n", ">a\n", ">a\nMK\n>a\nMK\n", ">a\n*\n",
    ">a\nMK**\n", ">a\nM1K\n", ">a\nMKB\n", ">a\nM K\n", ">a\nM\tK\n", ">a\nMK\n>b\n",
]


@pytest.mark.parametrize("text", BAD_FILES)
def test_bad_files_refused_on_command_line(text):
    r = run_cli(write_file(text))
    assert r.returncode != 0
    assert r.stdout == ""
    assert r.stderr.strip() != ""
    assert "Traceback" not in r.stderr


def test_wrong_arguments_and_missing_or_undecodable_files_refused():
    path = write_file(">a\nMK\n")
    bad_calls = [[], [path, path], [str(FOLDER / "no_such_file.fasta")]]
    SCRATCH.write_bytes(b">a\n\xff\xfe\n")
    bad_calls.append([str(SCRATCH)])
    for args in bad_calls:
        r = run_cli(*args)
        assert r.returncode != 0, args
        assert r.stdout == "", args
        assert r.stderr.strip() != "", args
        assert "Traceback" not in r.stderr, args


def test_good_crlf_file_without_final_newline():
    out = app.answer([write_file(">a b\r\nmk*\r\n\r\n>c\r\nW")])
    check_output(out, [reference_row("a", "MK*"), reference_row("c", "W")])


def test_zero_gravy_printed_without_minus_sign():
    seq = "IR" * 1000 + "LK"  # hydropathy sums to -0.1 over 2002 residues
    out = app.answer([write_file(f">z\n{seq}\n")])
    assert out.split("\n")[1].split("\t")[3] == "0.0000"
    check_output(out, [reference_row("z", seq)])
