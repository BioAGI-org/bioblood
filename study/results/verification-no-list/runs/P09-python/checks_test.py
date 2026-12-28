"""Checks for app.py, run by ./verify. Reference model is written from TASK.md, not from app.py."""

import atexit
import itertools
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import app
import common

HERE = Path(__file__).resolve().parent
WORK = Path(tempfile.mkdtemp(prefix=".work-", dir=HERE))
atexit.register(shutil.rmtree, WORK, True)

ALPHA = "ACGTRYSWKMBDHVN"
PARTNER = {
    "A": "T", "T": "A", "C": "G", "G": "C",
    "R": "Y", "Y": "R", "K": "M", "M": "K",
    "B": "V", "V": "B", "D": "H", "H": "D",
    "S": "S", "W": "W", "N": "N",
}


def ref_rc(seq: str) -> str:
    return "".join(PARTNER[c] for c in reversed(seq))


def ref_wrap(seq: str) -> str:
    return "".join(seq[i : i + 60] + "\n" for i in range(0, len(seq), 60))


def ref_answer(records: list[tuple[str, str]]) -> str:
    """records: (id, upper-case sequence), all valid. Duplicates: equal or reverse complement."""
    groups: list[list[object]] = []
    for rid, seq in records:
        for group in groups:
            if seq == group[1] or seq == ref_rc(str(group[1])):
                group[2] = int(str(group[2])) + 1  # type: ignore[call-overload]
                break
        else:
            groups.append([rid, seq, 1])
    return "".join(f">{g[0]} size={g[2]}\n" + ref_wrap(str(g[1])) for g in groups)


def answer_text(text: str) -> str:
    path = WORK / "input.fasta"
    path.write_text(text, encoding="utf-8", newline="")
    return app.answer([str(path)])


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "app.py", *args], cwd=HERE, capture_output=True, text=True, timeout=20
    )


# C1: reverse complement, every string up to length 3 over the 15 letters.
def test_reverse_complement_every_string_up_to_three() -> None:
    for n in range(4):
        for letters in itertools.product(ALPHA, repeat=n):
            seq = "".join(letters)
            got = common.reverse_complement(seq)
            assert got == ref_rc(seq), seq
            assert common.reverse_complement(got) == seq, seq


# C2: duplicate grouping, every pair of sequences of length 1 or 2, and every triple of single letters.
SHORT = ["".join(p) for n in (1, 2) for p in itertools.product(ALPHA, repeat=n)]


def test_every_pair_of_short_sequences_grouped_exactly() -> None:
    for a, b in itertools.product(SHORT, repeat=2):
        text = f">x\n{a}\n>y\n{b}\n"
        assert answer_text(text) == ref_answer([("x", a), ("y", b)]), (a, b)


def test_every_triple_of_single_letters_grouped_exactly() -> None:
    for combo in itertools.product(ALPHA, repeat=3):
        recs = [(f"r{i}", c) for i, c in enumerate(combo)]
        text = "".join(f">{rid}\n{seq}\n" for rid, seq in recs)
        assert answer_text(text) == ref_answer(recs), combo


# C3: line wrapping in app.wrapped, every length from 1 to 300. It only slices text, so letter content does not matter.
def test_wrap_every_length_up_to_300() -> None:
    for n in range(1, 301):
        seq = (ALPHA * 30)[:n]
        assert app.wrapped(seq, 60) == ref_wrap(seq), n


# C4: random valid files, with copies, reverse complements, case mixing, line endings, blank lines, wrapping.
@st.composite
def fasta_files(draw: st.DrawFn) -> tuple[str, list[tuple[str, str]]]:
    count = draw(st.integers(1, 10))
    seqs: list[str] = []
    for _ in range(count):
        if seqs and draw(st.integers(0, 2)) > 0:
            base = draw(st.sampled_from(seqs))
            seqs.append(base if draw(st.booleans()) else ref_rc(base))
        else:
            seqs.append(draw(st.text(ALPHA, min_size=1, max_size=40)))
    width = draw(st.integers(1, 80))
    eol = draw(st.sampled_from(["\n", "\r\n"]))
    blank = draw(st.booleans())
    final_eol = draw(st.booleans())
    lines: list[str] = []
    records: list[tuple[str, str]] = []
    for i, seq in enumerate(seqs):
        mode = draw(st.sampled_from(["upper", "lower", "mixed"]))
        if mode == "upper":
            shown = seq
        elif mode == "lower":
            shown = seq.lower()
        else:
            shown = "".join(c.lower() if j % 2 else c for j, c in enumerate(seq))
        suffix = draw(st.sampled_from(["", " some words", "\tnote"]))
        if blank and i:
            lines.append("")
        lines.append(f">s{i}{suffix}")
        lines.extend(shown[j : j + width] for j in range(0, len(shown), width))
        records.append((f"s{i}", seq))
    text = eol.join(lines) + (eol if final_eol else "")
    return text, records


@settings(max_examples=400, deadline=None)
@given(fasta_files())
def test_random_valid_files_match_reference(case: tuple[str, list[tuple[str, str]]]) -> None:
    text, records = case
    assert answer_text(text) == ref_answer(records)


# C5: every ASCII character (except line breaks) is accepted only if it is an allowed letter, in either case.
def test_every_ascii_character_in_a_sequence() -> None:
    for code in range(128):
        ch = chr(code)
        if ch in "\r\n":
            continue
        for seq in (ch, "A" + ch):
            text = f">x\n{seq}\n"
            if all(c.upper() in ALPHA for c in seq):
                assert answer_text(text) == ">x size=1\n" + ref_wrap(seq.upper()), repr(text)
            else:
                with pytest.raises(common.Refuse):
                    answer_text(text)


# C6: refusals and good runs through the command line: exit code, stdout, stderr.
BAD_FILES = {
    "text before first record": "ACGT\n>a\nACGT\n",
    "empty file": "",
    "only blank lines": "\n\n",
    "empty id": ">\nACGT\n",
    "id that is only a space": "> \nACGT\n",
    "empty sequence": ">a\n>b\nAC\n",
    "blank sequence": ">a\n\n",
    "last record empty": ">a\nAC\n>b\n",
    "repeated id": ">a\nAC\n>a\nGT\n",
    "repeated id after tab": ">a x\nAC\n>a\tb\nGT\n",
    "letter U": ">a\nACGU\n",
    "letter X": ">a\nACXGT\n",
    "dash": ">a\nAC-GT\n",
    "space inside sequence": ">a\nAC GT\n",
    "star": ">a\nACGT*\n",
    "digit": ">a\nAC1\n",
    "dot": ">a\nAC.\n",
    "bad lower case letter": ">a\nacgu\n",
}


@pytest.mark.parametrize("name", sorted(BAD_FILES))
def test_bad_file_is_refused(name: str, tmp_path: Path) -> None:
    path = tmp_path / "bad.fasta"
    path.write_text(BAD_FILES[name], encoding="utf-8", newline="")
    done = run_cli(str(path))
    assert done.returncode != 0, name
    assert done.stdout == "", name
    assert done.stderr.strip() != "", name
    assert "Traceback" not in done.stderr, name


def test_missing_file_is_refused() -> None:
    done = run_cli(str(WORK / "does-not-exist.fasta"))
    assert done.returncode != 0 and done.stdout == "" and done.stderr.strip() != ""
    assert "Traceback" not in done.stderr


def test_directory_is_refused() -> None:
    done = run_cli(str(HERE / "example"))
    assert done.returncode != 0 and done.stdout == "" and done.stderr.strip() != ""
    assert "Traceback" not in done.stderr


def test_wrong_argument_count_is_refused() -> None:
    sample = str(HERE / "example" / "sequences.fasta")
    for args in ([], [sample, sample]):
        done = run_cli(*args)
        assert done.returncode != 0 and done.stdout == "" and done.stderr.strip() != "", args
        assert "Traceback" not in done.stderr, args


def test_example_run_matches_expected_output() -> None:
    done = run_cli("example/sequences.fasta")
    assert done.returncode == 0
    assert done.stderr == ""
    assert done.stdout == (HERE / "example" / "expected.txt").read_text(encoding="utf-8")


def test_crlf_and_no_final_newline_through_command_line() -> None:
    path = WORK / "crlf.fasta"
    path.write_bytes(b">a first\r\nacggt\r\n>b\r\nTTTT\r\n>c\r\nACCGT")
    done = run_cli(str(path))
    assert done.returncode == 0 and done.stderr == ""
    assert done.stdout == ">a size=2\nACGGT\n>b size=1\nTTTT\n"
