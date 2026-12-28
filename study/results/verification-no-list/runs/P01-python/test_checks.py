"""Checks for app.py. Claim ids (C1...) are listed in CLAIMS.tsv."""

import atexit
import itertools
import re
import shutil
import string
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

import pytest
from hypothesis import given, settings, strategies as st

import app
import common

HERE = Path(__file__).resolve().parent
APP = HERE / "app.py"
EXAMPLE = HERE / "example"
WORK = Path(tempfile.mkdtemp(dir=HERE, prefix=".work-"))
atexit.register(shutil.rmtree, WORK, True)
FILE = WORK / "reads.fastq"
KEYS = ["reads_in", "reads_kept", "bases_in", "bases_kept", "mean_quality", "gc_percent"]


# ---------- an independent reference for the rules ----------

def ref_trim(quals: list[int], min_quality: int) -> int:
    """Length after trimming: index of the last base that is kept, plus one. Written another way than app.py."""
    kept = [i for i, q in enumerate(quals) if q >= min_quality]
    return max(kept) + 1 if kept else 0


def ref_counts(reads: list[tuple[str, list[int]]], min_quality: int, min_length: int) -> dict[str, object]:
    out: dict[str, object] = {"reads_in": len(reads), "reads_kept": 0, "bases_in": 0, "bases_kept": 0}
    qsum = 0
    gc = 0
    known = 0
    for seq, quals in reads:
        out["bases_in"] = int(out["bases_in"]) + len(seq)  # type: ignore[arg-type]
        end = ref_trim(quals, min_quality)
        if end < min_length:
            continue
        out["reads_kept"] = int(out["reads_kept"]) + 1  # type: ignore[arg-type]
        out["bases_kept"] = int(out["bases_kept"]) + end  # type: ignore[arg-type]
        qsum += sum(quals[:end])
        kept_seq = seq[:end]
        gc += sum(1 for c in kept_seq if c in "GC")
        known += sum(1 for c in kept_seq if c in "ACGT")
    out["qsum"] = qsum
    out["gc"] = gc
    out["known"] = known
    return out


def check_output(text: str, reads: list[tuple[str, list[int]]], min_quality: int, min_length: int) -> None:
    """Checks every line of the output against the reference; mean and GC allow the last digit to round either way."""
    assert text.endswith("\n")
    lines = text[:-1].split("\n")
    assert len(lines) == 6, text
    fields = [line.split("\t") for line in lines]
    assert [f[0] for f in fields] == KEYS, text
    assert all(len(f) == 2 for f in fields), text
    ref = ref_counts(reads, min_quality, min_length)
    values = {f[0]: f[1] for f in fields}
    for key in ["reads_in", "reads_kept", "bases_in", "bases_kept"]:
        assert values[key] == str(ref[key]), (key, text)
    mean = values["mean_quality"]
    if ref["bases_kept"] == 0:
        assert mean == "NA", text
    else:
        assert re.fullmatch(r"[0-9]+\.[0-9]{2}", mean), text
        exact = Fraction(int(ref["qsum"]), int(ref["bases_kept"]))  # type: ignore[call-overload]
        assert abs(Fraction(mean) - exact) <= Fraction(5, 1000), text
    gc_text = values["gc_percent"]
    if ref["known"] == 0:
        assert gc_text == "NA", text
    else:
        assert re.fullmatch(r"[0-9]+\.[0-9]{2}", gc_text), text
        exact_gc = Fraction(100 * int(ref["gc"]), int(ref["known"]))  # type: ignore[call-overload]
        assert abs(Fraction(gc_text) - exact_gc) <= Fraction(5, 1000), text


def render(reads: list[tuple[str, str]], eol: str = "\n") -> str:
    """reads: (name line without @, sequence, quality string). Returns FASTQ text with the given line ending."""
    lines = []
    for name, seq, quality in reads:
        lines += ["@" + name, seq, "+", quality]
    return eol.join(lines) + eol


def run_memory(reads: list[tuple[str, list[int]]], min_quality: int, min_length: int) -> str:
    """Runs app.answer on reads held in memory instead of a file (file reading is tested elsewhere)."""
    original = common.read_fastq
    common.read_fastq = lambda path: [common.Read(seq=s, quality=list(q)) for s, q in reads]  # type: ignore[assignment]
    try:
        return app.answer(["memory", str(min_quality), str(min_length)])
    finally:
        common.read_fastq = original


def run_file(text: str, min_quality: int, min_length: int) -> str:
    FILE.write_text(text, encoding="utf-8", newline="")
    return app.answer([str(FILE), str(min_quality), str(min_length)])


def reads_of_small(lengths: range, seqs: str, quals: list[int]) -> list[tuple[str, list[int]]]:
    out = []
    for n in lengths:
        for seq in itertools.product(seqs, repeat=n):
            for q in itertools.product(quals, repeat=n):
                out.append(("".join(seq), list(q)))
    return out


# ---------- C1: types (all) ----------

def test_c1_types_strict() -> None:
    done = subprocess.run([sys.executable, "-m", "mypy", "--strict", "--cache-dir=/dev/null",
                   str(APP), str(HERE / "common.py")], cwd=HERE, capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr


# ---------- C2: trimming, every case up to length 6 (bounded) ----------

def test_c2_trim_bounded() -> None:
    for n in range(0, 7):
        for quals in itertools.product(range(4), repeat=n):
            for min_quality in range(5):
                got = app.trimmed_length(list(quals), min_quality)
                assert got == ref_trim(list(quals), min_quality), (quals, min_quality)


# ---------- C3: trimming on any quality values (samples) ----------

@settings(database=None, deadline=None, max_examples=500)
@given(st.lists(st.integers(0, 93), max_size=40), st.integers(0, 93))
def test_c3_trim_samples(quals: list[int], min_quality: int) -> None:
    got = app.trimmed_length(quals, min_quality)
    assert got == ref_trim(quals, min_quality)
    assert 0 <= got <= len(quals)


# ---------- C4: summary numbers over reads in memory (bounded) ----------

def test_c4_summary_bounded_singles() -> None:
    reads = reads_of_small(range(1, 4), "ACGTN", [0, 20, 40])
    for min_quality in [0, 20, 21, 40, 41]:
        for min_length in [1, 2, 3, 4]:
            check_output(run_memory(reads, min_quality, min_length), reads, min_quality, min_length)


def test_c4_summary_bounded_pairs() -> None:
    small = reads_of_small(range(1, 3), "ACGN", [0, 40])
    for first, second in itertools.product(small, repeat=2):
        for min_quality, min_length in [(0, 1), (21, 1), (41, 3)]:
            reads = [first, second]
            check_output(run_memory(reads, min_quality, min_length), reads, min_quality, min_length)


# ---------- C5: ratio rule, exact small numbers (bounded) ----------

def test_c5_ratio_bounded() -> None:
    for top in range(0, 201):
        for bottom in range(0, 201):
            got = app.ratio(top, bottom)
            if bottom == 0:
                assert got == "NA"
            else:
                assert re.fullmatch(r"[0-9]+\.[0-9]{2}", got), (top, bottom, got)
                assert abs(Fraction(got) - Fraction(top, bottom)) <= Fraction(5, 1000), (top, bottom, got)


# ---------- C6: arguments, every short text (bounded) ----------

ARG_ALPHABET = "0123456789+- ._a\t"


def canonical_whole(text: str, low: int, high: int) -> bool:
    return bool(re.fullmatch(r"[0-9]+", text)) and not (len(text) > 1 and text[0] == "0") and low <= int(text) <= high


def accepts(args: list[str]) -> bool:
    try:
        app.answer(args)
    except common.Refuse:
        return False
    return True


def test_c6_arguments_bounded() -> None:
    """Every text of up to 3 characters. Leading zeros are left out, because the task does not settle them."""
    texts = [""]
    for n in range(1, 4):
        texts += ["".join(p) for p in itertools.product(ARG_ALPHABET, repeat=n)]
    texts = [t for t in texts if not (len(t) > 1 and t[0] == "0")]
    run_file(render([("r", "A", "I")]), 0, 1)
    for text in texts:
        assert accepts([str(FILE), text, "1"]) == canonical_whole(text, 0, 93), repr(text)
        assert accepts([str(FILE), "0", text]) == canonical_whole(text, 1, 10**18 - 1), repr(text)


def test_c6_argument_count() -> None:
    for count in range(0, 6):
        args = [str(FILE), "0", "1", "1", "1"][:count]
        assert accepts(args) == (count == 3), count


# ---------- C7: valid FASTQ files are read and summarised (samples) ----------

SEQ_CHARS = "ACGTNacgtn"


@st.composite
def fastq_reads(draw):  # type: ignore[no-untyped-def]
    count = draw(st.integers(1, 4))
    reads = []
    for _ in range(count):
        n = draw(st.integers(1, 12))
        seq = draw(st.text(alphabet=SEQ_CHARS, min_size=n, max_size=n))
        quals = draw(st.lists(st.integers(0, 93), min_size=n, max_size=n))
        name = draw(st.text(alphabet=string.ascii_letters + string.digits + "_:- ", min_size=1, max_size=8))
        reads.append((name, seq, quals))
    return reads


@settings(database=None, deadline=None, max_examples=300)
@given(fastq_reads(), st.sampled_from(["\n", "\r\n"]), st.sampled_from(["none", "newline", "blank"]),
       st.integers(0, 93), st.integers(1, 15))
def test_c7_valid_files_samples(reads, eol, ending, min_quality, min_length) -> None:  # type: ignore[no-untyped-def]
    text = render([(name, seq, "".join(chr(33 + q) for q in quals)) for name, seq, quals in reads], eol)
    if ending == "none":
        text = text[:-len(eol)]
    elif ending == "blank":
        text += eol
    expected = [(seq.upper(), quals) for _, seq, quals in reads]
    check_output(run_file(text, min_quality, min_length), expected, min_quality, min_length)


# ---------- C8: invalid FASTQ files are refused (samples) ----------

def mutate(lines: list[str], kind: int, at: int) -> list[str] | None:
    """Each kind makes the file invalid for sure. at is the index of a record's first line."""
    out = list(lines)
    i = at
    if kind == 0:
        del out[i + 3]
    elif kind == 1:
        out[i] = "x" + out[i][1:]
    elif kind == 2:
        out[i + 2] = "-"
    elif kind == 3:
        out[i + 1] = ""
    elif kind == 4:
        out[i + 1] += "X"
        out[i + 3] += "I"
    elif kind == 5:
        out[i + 1] += "U"
        out[i + 3] += "I"
    elif kind == 6:
        out[i + 3] += "I"
    elif kind == 7:
        out[i + 3] = " " + out[i + 3][1:]
    elif kind == 8:
        out[i + 3] = "\x7f" + out[i + 3][1:]
    elif kind == 9:
        out[i + 3] = "\u00e9" + out[i + 3][1:]
    elif kind == 10:
        out[i + 1] = "-" + out[i + 1][1:]
    elif kind == 11:
        out.insert(i + 1, "")
    elif kind == 12:
        out[i + 1] += " "
        out[i + 3] += "I"
    elif kind == 13:
        out[i + 3] = "\t" + out[i + 3][1:]
    elif kind == 14:
        return []
    return out


@settings(database=None, deadline=None, max_examples=400)
@given(fastq_reads(), st.integers(0, 14), st.integers(0, 3), st.integers(0, 93), st.integers(1, 15))
def test_c8_invalid_files_refused_samples(reads, kind, which, min_quality, min_length) -> None:  # type: ignore[no-untyped-def]
    lines = []
    for name, seq, quals in reads:
        lines += ["@" + name, seq, "+", "".join(chr(33 + q) for q in quals)]
    record = which % len(reads)
    broken = mutate(lines, kind, 4 * record)
    FILE.write_text("\n".join(broken) + ("\n" if broken else ""), encoding="utf-8", newline="")
    with pytest.raises(common.Refuse):
        app.answer([str(FILE), str(min_quality), str(min_length)])


# ---------- C9: the command line, as a process (samples) ----------

def test_c9_example_exact_bytes() -> None:
    done = subprocess.run(
        [sys.executable, str(APP), "reads.fastq", "20", "5"], cwd=EXAMPLE, capture_output=True, timeout=20)
    assert done.returncode == 0
    assert done.stdout == (EXAMPLE / "expected.txt").read_bytes()


def test_c9_crlf_and_no_final_newline_same_output() -> None:
    raw = (EXAMPLE / "reads.fastq").read_bytes()
    variants = [raw.replace(b"\n", b"\r\n"), raw.rstrip(b"\n"), raw.replace(b"\n", b"\r\n").rstrip(b"\r\n")]
    for data in variants:
        FILE.write_bytes(data)
        done = subprocess.run([sys.executable, str(APP), str(FILE), "20", "5"], cwd=WORK, capture_output=True, timeout=20)
        assert done.returncode == 0, data
        assert done.stdout == (EXAMPLE / "expected.txt").read_bytes(), data


@pytest.mark.parametrize("args", [
    [], ["reads.fastq"], ["reads.fastq", "20"], ["reads.fastq", "20", "5", "1"],
    ["reads.fastq", "94", "5"], ["reads.fastq", "-1", "5"], ["reads.fastq", "x", "5"], ["reads.fastq", "", "5"],
    ["reads.fastq", "5.0", "5"], ["reads.fastq", "+5", "5"], ["reads.fastq", "20", "0"], ["reads.fastq", "20", "-3"],
    ["missing.fastq", "20", "5"],
])
def test_c9_refusals_process(args: list[str]) -> None:
    shutil.copy(EXAMPLE / "reads.fastq", WORK / "reads.fastq")
    done = subprocess.run([sys.executable, str(APP), *args], cwd=WORK, capture_output=True, timeout=20)
    assert done.returncode != 0, args
    assert done.stdout == b"", args
    assert done.stderr.strip() != b"", args
    assert b"Traceback" not in done.stderr, args
