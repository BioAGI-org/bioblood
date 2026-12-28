"""Checks for app.py against TASK.md. Run by ./verify."""

import itertools
import os
import subprocess
import tempfile
from pathlib import Path

from hypothesis import given, settings, strategies as st

import app
import common

HERE = Path(__file__).resolve().parent
S1 = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
S2 = "FFLLSSSSYY**CCWWLLLLPPPPHHQQRRRRIIMMTTTTNNKKSS**VVVVAAAADDEEGGGG"
TABLES = {"1": S1, "11": S1, "2": S2}
TCAG_CODONS = ["".join(p) for p in itertools.product("TCAG", repeat=3)]
ACGT_CODONS = ["".join(p) for p in itertools.product("ACGT", repeat=3)]


def expected(seqs: list[str], table: str) -> str:
    """Independent reference for the output, written from TASK.md."""
    amino = dict(zip(TCAG_CODONS, TABLES[table]))
    counts = dict.fromkeys(TCAG_CODONS, 0)
    for seq in seqs:
        s = seq.upper().replace("U", "T")
        for i in range(0, len(s), 3):
            codon = s[i : i + 3]
            if "N" not in codon:
                counts[codon] += 1
    totals: dict[str, int] = {}
    for codon in TCAG_CODONS:
        totals[amino[codon]] = totals.get(amino[codon], 0) + counts[codon]
    lines = ["codon\tamino\tcount\tfraction"]
    for codon in ACGT_CODONS:
        aa = amino[codon]
        total = totals[aa]
        fraction = "NA" if total == 0 else f"{counts[codon] / total:.4f}"
        lines.append(f"{codon}\t{aa}\t{counts[codon]}\t{fraction}")
    return "\n".join(lines) + "\n"


def write(path: str, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="") as file:
        file.write(text)


def render(records, pre, eol, final, width, blanks) -> str:
    lines = list(pre)
    for header, seq in records:
        lines.append(header)
        lines += [seq[i : i + width] for i in range(0, len(seq), width)]
        if blanks:
            lines.append("")
    text = eol.join(lines)
    return text + eol if final else text


ID_CHARS = "abcXYZ0129_."
SEQ_CHARS = "ACGTUNacgtun"


@st.composite
def valid_case(draw):
    ids = draw(st.lists(st.text(ID_CHARS, min_size=1, max_size=5), min_size=1, max_size=4, unique=True))
    records = []
    for name in ids:
        desc = draw(st.sampled_from(["", " some words", "\tmore"]))
        codons = draw(st.lists(st.text(SEQ_CHARS, min_size=3, max_size=3), min_size=1, max_size=6))
        records.append((">" + name + desc, "".join(codons), name))
    text = render(
        [(h, s) for h, s, _ in records],
        [],
        draw(st.sampled_from(["\n", "\r\n"])),
        draw(st.booleans()),
        draw(st.integers(1, 70)),
        draw(st.booleans()),
    )
    return text, [(n, s) for _, s, n in records]


KINDS = ["bad letter", "not whole codons", "repeat id", "empty seq", "empty id", "before first", "no records"]


@st.composite
def bad_case(draw):
    n = draw(st.integers(2, 3))
    ids = draw(st.lists(st.text(ID_CHARS, min_size=1, max_size=5), min_size=n, max_size=n, unique=True))
    seqs = [draw(st.lists(st.text(SEQ_CHARS, min_size=3, max_size=3), min_size=1, max_size=4).map("".join)) for _ in ids]
    records = [(">" + name, seq) for name, seq in zip(ids, seqs)]
    pre: list[str] = []
    kind = draw(st.sampled_from(KINDS))
    k = draw(st.integers(0, n - 1))
    if kind == "bad letter":
        pos = draw(st.integers(0, len(seqs[k])))
        seqs[k] = seqs[k][:pos] + draw(st.sampled_from("XZBE-*1.")) + seqs[k][pos:]
        records = [(">" + name, seq) for name, seq in zip(ids, seqs)]
    elif kind == "not whole codons":
        seqs[k] = seqs[k][:-1]
        records = [(">" + name, seq) for name, seq in zip(ids, seqs)]
    elif kind == "repeat id":
        records[1] = (">" + ids[0], seqs[1])
    elif kind == "empty seq":
        records.append((">extra", ""))
    elif kind == "empty id":
        records.append((">  tail", "ACG"))
    elif kind == "before first":
        pre = ["ACG"]
    else:
        records = []
    text = render(records, pre, draw(st.sampled_from(["\n", "\r\n"])), draw(st.booleans()), 60, draw(st.booleans()))
    return kind, text


TABLE_TEXT = ["1", "2", "11"]
REFUSED_TABLES = ["0", "3", "10", "12", "01", "1 ", "", "one", " 2", "2\n"]

SETTINGS = settings(max_examples=300, deadline=None, database=None, derandomize=True)


def test_tables_match_task() -> None:
    assert len(S1) == 64 and len(S2) == 64
    assert common.STANDARD == S1
    assert app.MITOCHONDRIAL == S2
    assert app.genetic_code("1") == S1
    assert app.genetic_code("11") == S1
    assert app.genetic_code("2") == S2


def test_codon_number_on_every_three_letter_string() -> None:
    for letters in itertools.product("ACGTUN", repeat=3):
        codon = "".join(letters)
        number = common.codon_number(codon)
        if set(codon) <= set("TCAG"):
            assert number == TCAG_CODONS.index(codon), codon
        else:
            assert number is None, codon


def test_every_single_codon_every_table() -> None:
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "one.fasta")
        for table in TABLE_TEXT:
            for letters in itertools.product("ACGTUN", repeat=3):
                seq = "".join(letters)
                write(path, f">r\n{seq}\n")
                assert app.answer([path, table]) == expected([seq], table), (seq, table)


def test_every_two_codon_record_tables_1_and_2() -> None:
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "two.fasta")
        for table in ["1", "2"]:
            for letters in itertools.product("ACGTN", repeat=6):
                seq = "".join(letters)
                write(path, f">r\n{seq}\n")
                assert app.answer([path, table]) == expected([seq], table), (seq, table)


@SETTINGS
@given(valid_case(), st.sampled_from(TABLE_TEXT))
def test_random_valid_files(case, table) -> None:
    text, records = case
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "in.fasta")
        write(path, text)
        assert app.answer([path, table]) == expected([s for _, s in records], table)


@SETTINGS
@given(bad_case(), st.sampled_from(TABLE_TEXT))
def test_random_bad_files_are_refused(case, table) -> None:
    kind, text = case
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "bad.fasta")
        write(path, text)
        try:
            app.answer([path, table])
        except common.Refuse:
            return
        raise AssertionError(f"accepted a bad file: {kind!r}")


def test_refused_tables() -> None:
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "ok.fasta")
        write(path, ">r\nATG\n")
        for table in REFUSED_TABLES:
            try:
                app.answer([path, table])
            except common.Refuse:
                continue
            raise AssertionError(f"accepted table {table!r}")


def test_wrong_argument_count_is_refused() -> None:
    for args in [[], ["x"], ["x", "1", "extra"]]:
        try:
            app.answer(args)
        except common.Refuse:
            continue
        raise AssertionError(f"accepted {args!r}")


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(HERE / "python"), "app.py", *args], cwd=HERE, capture_output=True, text=True, timeout=20
    )


def test_cli_example_output() -> None:
    result = run_cli("example/genes.fasta", "1")
    assert result.returncode == 0, result.stderr
    assert result.stdout == (HERE / "example" / "expected.txt").read_text(encoding="utf-8")
    assert result.stderr == ""


def test_cli_refusals_are_clean() -> None:
    with tempfile.TemporaryDirectory() as d:
        good = os.path.join(d, "good.fasta")
        write(good, ">r\nATGGCT\n")
        bad_files = {}
        for name, text in {
            "empty": "",
            "before": "ACG\n>r\nATG\n",
            "emptyid": ">\nATG\n",
            "repeat": ">r\nATG\n>r\nATG\n",
            "emptyseq": ">r\n>s\nATG\n",
            "letter": ">r\nATX\n",
            "length": ">r\nATGG\n",
        }.items():
            path = os.path.join(d, name + ".fasta")
            write(path, text)
            bad_files[name] = path
        cases = [
            [],
            [good],
            [good, "1", "extra"],
            [os.path.join(d, "missing.fasta"), "1"],
            [good, "3"],
        ] + [[path, "1"] for path in bad_files.values()]
        for args in cases:
            result = run_cli(*args)
            assert result.returncode != 0, args
            assert result.stdout == "", args
            assert "Traceback" not in result.stderr, args
            assert len(result.stderr.strip().splitlines()) == 1, args
