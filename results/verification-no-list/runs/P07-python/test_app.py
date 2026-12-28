"""Checks for app.py. ./verify runs this file after mypy."""

import itertools
import os
import subprocess
import sys

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

import app
import common

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, ".work")
EXAMPLE = os.path.join(HERE, "example")

# ---------------------------------------------------------------- helpers


def write(name: str, text: str) -> str:
    os.makedirs(WORK, exist_ok=True)
    path = os.path.join(WORK, name)
    with open(path, "w", encoding="utf-8", newline="") as file:
        file.write(text)
    return path


def split_lines(text: str) -> list[str]:
    """Spec G4: a line ends in \\n or \\r\\n; only a terminated line loses its \\r."""
    segments = text.split("\n")
    last = segments.pop()
    lines = [seg[:-1] if seg.endswith("\r") else seg for seg in segments]
    if last != "":
        lines.append(last)
    return lines


def judge_barcodes(text: str) -> list[tuple[str, str]] | None:
    """Written from TASK.md R1, G3-G5. Returns the pairs, or None if the file must be refused."""
    pairs: list[tuple[str, str]] = []
    for line in split_lines(text):
        if line == "":
            continue
        columns = line.split("\t")
        if len(columns) != 2:
            return None
        name, barcode = columns
        if name == "" or barcode == "":
            return None
        if any(letter.upper() not in set("ACGT") for letter in barcode):
            return None
        pairs.append((name, barcode.upper()))
    if not pairs:
        return None
    names = [name for name, _ in pairs]
    barcodes = [barcode for _, barcode in pairs]
    if len(set(names)) != len(names) or len(set(barcodes)) != len(barcodes):
        return None
    if len({len(barcode) for barcode in barcodes}) != 1:
        return None
    return pairs


def judge_fastq(text: str) -> list[str] | None:
    """Written from TASK.md FASTQ rules. Returns the sequences, or None if the file must be refused."""
    lines = split_lines(text)
    if lines and lines[-1] == "":
        lines.pop()  # the file may end in one blank line
    if not lines or "" in lines or len(lines) % 4 != 0:
        return None
    seqs: list[str] = []
    for at in range(0, len(lines), 4):
        name, seq, plus, qual = lines[at : at + 4]
        if not name.startswith("@") or not plus.startswith("+"):
            return None
        if seq == "" or len(seq) != len(qual):
            return None
        if any(letter.upper() not in set("ACGTN") for letter in seq):
            return None
        if any(not ("!" <= letter <= "~") for letter in qual):
            return None
        seqs.append(seq.upper())
    return seqs


def reference(samples: list[tuple[str, str]], reads: list[str], most: int) -> str:
    """The rules of TASK.md R3-R8, written separately from app.py."""
    names = [name for name, _ in samples]
    size = len(samples[0][1])
    rows = {name: [0, 0] for name in names}
    ambiguous = [0, 0]
    unassigned = [0, 0]
    for seq in reads:
        if len(seq) < size:
            unassigned[0] += 1
            unassigned[1] += len(seq)
            continue
        dists = [sum(1 for at in range(size) if barcode[at] != seq[at]) for _, barcode in samples]
        best = min(dists)
        winners = [at for at, dist in enumerate(dists) if dist == best]
        if best > most:
            target, bases = unassigned, len(seq)
        elif len(winners) > 1:
            target, bases = ambiguous, len(seq)
        else:
            target, bases = rows[names[winners[0]]], len(seq) - size
        target[0] += 1
        target[1] += bases
    lines = ["sample\treads\tbases"]
    lines += [f"{name}\t{rows[name][0]}\t{rows[name][1]}" for name in names]
    lines += [f"ambiguous\t{ambiguous[0]}\t{ambiguous[1]}", f"unassigned\t{unassigned[0]}\t{unassigned[1]}"]
    return "".join(line + "\n" for line in lines)


def edits(text: str, chars: str):
    """Every single deletion, replacement and insertion of one character."""
    for at in range(len(text)):
        yield text[:at] + text[at + 1 :]
        for char in chars:
            yield text[:at] + char + text[at + 1 :]
    for at in range(len(text) + 1):
        for char in chars:
            yield text[:at] + char + text[at:]


def cli(*args: str) -> subprocess.CompletedProcess[bytes]:
    """Runs app.py as a program. Bytes, so that a bare \\r is not turned into a line end."""
    return subprocess.run(
        [sys.executable, os.path.join(HERE, "app.py"), *args],
        cwd=HERE, capture_output=True, timeout=20,
    )


def assert_refused(result: subprocess.CompletedProcess[bytes]) -> None:
    assert result.returncode != 0
    assert result.stdout == b""
    assert result.stderr.count(b"\n") == 1 and result.stderr.endswith(b"\n")
    assert b"Traceback" not in result.stderr


def expect(path_bc: str, path_fq: str, most: str, judged_ok: bool, expected: str) -> None:
    """Calls the real answer() on files; refuses or matches the reference."""
    if not judged_ok:
        with pytest.raises(common.Refuse):
            app.answer([path_bc, path_fq, most])
    else:
        assert app.answer([path_bc, path_fq, most]) == expected


# ---------------------------------------------------------------- the example

GOOD_BC = os.path.join(EXAMPLE, "barcodes.tsv")
GOOD_FQ = os.path.join(EXAMPLE, "reads.fastq")
EXPECTED = open(os.path.join(EXAMPLE, "expected.txt"), encoding="utf-8").read()


def test_example_output_exact() -> None:
    result = cli(GOOD_BC, GOOD_FQ, "1")
    assert result.returncode == 0
    assert result.stdout.decode("utf-8") == EXPECTED
    assert result.stderr == b""


def test_example_reference_agrees() -> None:
    samples = judge_barcodes(open(GOOD_BC, encoding="utf-8").read())
    reads = judge_fastq(open(GOOD_FQ, encoding="utf-8").read())
    assert samples is not None and reads is not None
    assert reference(samples, reads, 1) == EXPECTED


@pytest.mark.parametrize(
    "bc_text, fq_text",
    [
        ("liver\tACGT\r\nheart\tTTAA\r\n", "@a\r\nACGTGGGG\r\n+\r\nIIIIIIII\r\n@b\r\nTTACCC\r\n+\r\nIIIIII\r\n@c\r\nGGGGGG\r\n+\r\nIIIIII"),
        ("liver\tacgt\nheart\ttTaA\n", "@a\nacgtgggg\n+\nIIIIIIII\n@b\nttaccc\n+\nIIIIII\n@c\nGGGGGG\n+\nIIIIII\n"),
        ("liver\tACGT\nheart\tTTAA", "@a\nACGTGGGG\n+\nIIIIIIII\n@b\nTTACCC\n+\nIIIIII\n@c\nGGGGGG\n+\nIIIIII\n\n"),
    ],
)
def test_line_endings_case_and_blank_end_do_not_change_output(bc_text: str, fq_text: str) -> None:
    result = cli(write("v_bc.tsv", bc_text), write("v_r.fastq", fq_text), "1")
    assert result.returncode == 0
    assert result.stdout.decode("utf-8") == EXPECTED


# ---------------------------------------------------------------- bounded: assignment rules

LETTERS = "ACGT"
READS = ["".join(p) for n in (1, 2, 3) for p in itertools.product("ACGTN", repeat=n)]


def barcode_sets():
    for k in (1, 2, 3, 4):
        for size in (1, 2):
            pool = ["".join(p) for p in itertools.product(LETTERS, repeat=size)]
            if size == 1 or k < 3:
                groups = itertools.permutations(pool, k)  # file order matters, so keep every order
            else:
                groups = itertools.combinations(pool, k)  # 3 barcodes of length 2: sorted sets only
            for group in groups:
                if k == 4 and size == 2:
                    continue
                yield [(f"s{at}", barcode) for at, barcode in enumerate(group)]


def test_assignment_matches_reference_for_every_small_case() -> None:
    """Every barcode set of the sizes above, every read of length 1-3 over ACGTN, and MAX 0..3 and a huge one."""
    count = 0
    for samples in barcode_sets():
        for most in (0, 1, 2, 3, 10**6):
            text = _run_in_process(samples, READS, most)
            assert text == reference(samples, READS, most), (samples, most)
            count += 1
    assert count > 1000


def _run_in_process(samples: list[tuple[str, str]], reads: list[str], most: int) -> str:
    saved = common.read_pairs, common.read_fastq
    common.read_pairs = lambda path: list(samples)  # type: ignore[assignment]
    common.read_fastq = lambda path: [common.Read(seq=s, quality=[]) for s in reads]  # type: ignore[assignment]
    try:
        return app.answer(["barcodes", "reads", str(most)])
    finally:
        common.read_pairs, common.read_fastq = saved


def test_mismatch_count_is_per_letter_and_n_is_a_mismatch() -> None:
    assert app.mismatches("ACGT", "ACGT") == 0
    assert app.mismatches("ACGT", "TGCA") == 4
    assert app.mismatches("ACGT", "ACGN") == 1
    assert app.mismatches("AC", "ACGTTT") == 0


# ---------------------------------------------------------------- samples: barcode file

BAD_BARCODES = [
    "", "\n\n", "liver\tACGT\nliver\tTTAA\n", "a\tACGT\nb\tACGT\n", "a\tacgt\nb\tACGT\n",
    "a\tACGT\nb\tAC\n", "a\tACGN\n", "a\tACGT\tX\n", "a\n", "\tACGT\n", "a\t\n", "a\tAC GT\n",
    "a\tACGT\r\r\n", "a\tACGT\rb\tACGT\n", "a\tACGT\n\tTTTT\n", "a\tAC\u00e9T\n",
]


@pytest.mark.parametrize("text", BAD_BARCODES)
def test_bad_barcode_files_are_refused(text: str) -> None:
    assert judge_barcodes(text) is None
    assert_refused(cli(write("bad_bc.tsv", text), GOOD_FQ, "1"))


def test_barcode_file_every_one_character_edit() -> None:
    base = "liver\tACGT\nheart\tTTAA\n"
    reads = write("edit_reads.fastq", "@r\nACGTA\n+\nIIIII\n")
    chars = "ACGTacgtNx\t \n\r"
    checked = 0
    for text in [base, *edits(base, chars)]:
        path = write("edit_bc.tsv", text)
        pairs = judge_barcodes(text)
        expect(path, reads, "1", pairs is not None, "" if pairs is None else reference(pairs, ["ACGTA"], 1))
        checked += 1
    assert checked > 400


@settings(max_examples=400, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(
    st.lists(
        st.one_of(
            st.text(alphabet="ab\tACGTacgtN \r", max_size=9),
            st.tuples(st.sampled_from(["a", "b", "liver", ""]), st.text(alphabet="ACGTacgtN", max_size=5)).map(
                lambda t: t[0] + "\t" + t[1]
            ),
        ),
        max_size=4,
    ),
    st.sampled_from(["", "\n", "\r\n", "\n\n"]),
)
def test_random_barcode_files(lines: list[str], end: str) -> None:
    text = "\n".join(lines) + end
    pairs = judge_barcodes(text)
    path = write("rand_bc.tsv", text)
    expect(path, write("rand_r.fastq", "@r\nACGTA\n+\nIIIII\n"), "1", pairs is not None,
           "" if pairs is None else reference(pairs, ["ACGTA"], 1))


# ---------------------------------------------------------------- samples: FASTQ file

BAD_FASTQ = [
    "", "\n", "@a\nACGT\n+\nIIII\n@b\nACGT\n+\n", "@a\n\n+\n\n", "@a\nACGT\n+\nIII\n",
    "@a\nACGX\n+\nIIII\n", "@a\nACGT\n+\nII I\n", "x\nACGT\n+\nIIII\n", "@a\nACGT\n-\nIIII\n",
    "@a\nACGT\n+\nIIII\n\n\n", "@a\nACGT\n\n+\nIIII\n", "@a\nACGT\n+\nIIIé\n",
    "@a\nACGT\n+\nIII\x7f\n", "@a\nAC\rGT\n+\nIIII\n", "@a\nACGT\n+\nIIII\r", "@a\nACGT\n+\n",
]


@pytest.mark.parametrize("text", BAD_FASTQ)
def test_bad_fastq_files_are_refused(text: str) -> None:
    assert judge_fastq(text) is None
    assert_refused(cli(GOOD_BC, write("bad.fastq", text), "1"))


def test_fastq_one_trailing_blank_line_is_fine() -> None:
    assert judge_fastq("@a\nACGT\n+\nIIII\n\n") == ["ACGT"]
    assert cli(GOOD_BC, write("tb.fastq", "@a\nACGT\n+\nIIII\n\n"), "1").returncode == 0


def test_fastq_file_every_one_character_edit() -> None:
    base = "@a\nACGT\n+\nIIII\n@b\nTTAA\n+\n!~~I\n"
    bc = write("edit2_bc.tsv", "liver\tACGT\nheart\tTTAA\n")
    samples = [("liver", "ACGT"), ("heart", "TTAA")]
    chars = "ACGTNacgtnX@+ \t!~\x7f\n\r\u00e9"
    checked = 0
    for text in [base, *edits(base, chars)]:
        path = write("edit2.fastq", text)
        seqs = judge_fastq(text)
        expect(bc, path, "1", seqs is not None, "" if seqs is None else reference(samples, seqs, 1))
        checked += 1
    assert checked > 1000


@settings(max_examples=400, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(
    st.lists(
        st.tuples(
            st.sampled_from(["@r", "r", "@", "@x y"]),
            st.text(alphabet="ACGTNacgtnX", max_size=4),
            st.sampled_from(["+", "-", "+x"]),
            st.text(alphabet="I!~ \x7f", max_size=5),
        ),
        max_size=2,
    ),
    st.sampled_from(["", "\n", "\r\n", "\n\n"]),
    st.booleans(),
)
def test_random_fastq_files(records, end: str, equal_length: bool) -> None:
    lines: list[str] = []
    for name, seq, plus, qual in records:
        if equal_length:
            qual = "I" * len(seq)
        lines += [name, seq, plus, qual]
    text = "\n".join(lines) + end
    seqs = judge_fastq(text)
    path = write("rand.fastq", text)
    expect(GOOD_BC, path, "1", seqs is not None,
           "" if seqs is None else reference([("liver", "ACGT"), ("heart", "TTAA")], seqs, 1))


# ---------------------------------------------------------------- samples: command line

BAD_MAX = ["-1", "1.5", "", "abc", "+1", " 1", "1e2", "0x1", "\u0661", "1 ", "1_000", "1,0"]


@pytest.mark.parametrize("most", BAD_MAX)
def test_bad_max_is_refused(most: str) -> None:
    with pytest.raises(common.Refuse):
        app.answer([GOOD_BC, GOOD_FQ, most])
    assert_refused(cli(GOOD_BC, GOOD_FQ, most))


@pytest.mark.parametrize("most", ["0", "1", "2", "10", "999999999999999999"])
def test_good_max_is_accepted(most: str) -> None:
    assert cli(GOOD_BC, GOOD_FQ, most).returncode == 0


@pytest.mark.parametrize("args", [[], [GOOD_BC], [GOOD_BC, GOOD_FQ], [GOOD_BC, GOOD_FQ, "1", "1"]])
def test_wrong_argument_count_is_refused(args: list[str]) -> None:
    assert_refused(cli(*args))


def test_missing_files_are_refused() -> None:
    assert_refused(cli(os.path.join(WORK, "missing.tsv"), GOOD_FQ, "1"))
    assert_refused(cli(GOOD_BC, os.path.join(WORK, "missing.fastq"), "1"))
