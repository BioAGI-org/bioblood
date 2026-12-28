"""Checks for app.py. Run them with ./verify. The claims are in CLAIMS.tsv."""

import itertools
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

import app
import common

HERE = Path(__file__).resolve().parent
APP = HERE / "app.py"
EXAMPLE = HERE / "example"
ALPHABET = "ARNDCQEGHILKMFPSTWYVBZX*"
DIAGONAL = {
    "A": 4, "R": 5, "N": 6, "D": 6, "C": 9, "Q": 5, "E": 5, "G": 6, "H": 8, "I": 4,
    "L": 4, "K": 5, "M": 5, "F": 6, "P": 7, "S": 4, "T": 5, "W": 11, "Y": 7, "V": 4,
    "B": 4, "Z": 4, "X": -1, "*": 1,
}
FULL = "".join(sorted(set(ALPHABET + "UO" + ALPHABET.lower())))
HEADER = "rank\tid\tscore\n"


def sub(a: str, b: str) -> int:
    return app.BLOSUM62[ALPHABET.index(a)][ALPHABET.index(b)]


def norm(seq: str) -> str:
    return seq.upper().replace("U", "X").replace("O", "X")


def ref_score(q: str, t: str) -> int:
    """Independent local alignment. A gap of length k is charged 10 + k (11 for the first letter, 1 each after),
    and every gap length is tried explicitly."""
    q = norm(q)
    t = norm(t)
    n, m = len(q), len(t)
    best_at = [[0] * (m + 1) for _ in range(n + 1)]
    best = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            value = max(0, best_at[i - 1][j - 1] + sub(q[i - 1], t[j - 1]))
            for k in range(1, i + 1):
                value = max(value, best_at[i - k][j] - (10 + k))
            for k in range(1, j + 1):
                value = max(value, best_at[i][j - k] - (10 + k))
            best_at[i][j] = value
            best = max(best, value)
    return best


def expected_text(query: str, records: list[tuple[str, str]], top: int) -> str:
    scored = []
    for rid, seq in records:
        score = ref_score(query, seq)
        if score > 0:
            scored.append((rid, score))
    scored.sort(key=lambda pair: -pair[1])
    text = HEADER
    for place, (rid, score) in enumerate(scored[:top], start=1):
        text += f"{place}\t{rid}\t{score}\n"
    return text


def wrap(seq: str, width: int = 7) -> list[str]:
    return [seq[k:k + width] for k in range(0, len(seq), width)]


def fasta_bytes(records: list[tuple[str, str]]) -> bytes:
    out = []
    for rid, seq in records:
        out.append(f">{rid}\n")
        out.extend(line + "\n" for line in wrap(seq))
    return "".join(out).encode()


def run_in_process(folder: Path, query: bytes, database: bytes, top: str) -> str:
    qp = folder / "q.fa"
    dp = folder / "d.fa"
    qp.write_bytes(query)
    dp.write_bytes(database)
    return app.answer([str(qp), str(dp), top])


def run_cli(*args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run([sys.executable, str(APP), *args], capture_output=True, timeout=60)


def words(alphabet: str, longest: int) -> list[str]:
    out = []
    for n in range(1, longest + 1):
        out.extend("".join(t) for t in itertools.product(alphabet, repeat=n))
    return out


# ---- C1: the matrix -------------------------------------------------------------------------------

def test_matrix_letters_shape_symmetry_and_diagonal() -> None:
    assert app.LETTERS == ALPHABET
    matrix = app.BLOSUM62
    assert len(matrix) == 24 and all(len(row) == 24 for row in matrix)
    for i in range(24):
        for j in range(24):
            assert matrix[i][j] == matrix[j][i], (ALPHABET[i], ALPHABET[j])
    for i, letter in enumerate(ALPHABET):
        assert matrix[i][i] == DIAGONAL[letter], letter


# ---- C2: every single pair of letters -------------------------------------------------------------

def test_every_letter_pair_scores_as_matrix() -> None:
    for a in ALPHABET:
        for b in ALPHABET:
            got = app.best_score(app.encode(a), app.encode(b))
            assert got == max(0, sub(a, b)), (a, b, got)


# ---- C3: every pair of short sequences, against the reference -------------------------------------

@pytest.mark.parametrize("alphabet,longest", [("WGC", 4), ("WC", 6)])
def test_every_pair_of_short_sequences(alphabet: str, longest: int) -> None:
    seqs = words(alphabet, longest)
    encoded = [app.encode(s) for s in seqs]
    for q, eq in zip(seqs, encoded):
        for t, et in zip(seqs, encoded):
            assert app.best_score(eq, et) == ref_score(q, t), (q, t)


# ---- C4: random pairs over the whole alphabet -----------------------------------------------------

@settings(max_examples=150, deadline=None, database=None)
@given(st.text(alphabet=FULL, min_size=1, max_size=25), st.text(alphabet=FULL, min_size=1, max_size=25))
def test_random_pairs_over_full_alphabet(q: str, t: str) -> None:
    got = app.best_score(app.encode(q.upper()), app.encode(t.upper()))
    assert got == ref_score(q, t)


# ---- C5 and C6: whole runs, random and explicit ---------------------------------------------------

@settings(max_examples=80, deadline=None, database=None, suppress_health_check=[HealthCheck.too_slow])
@given(
    st.lists(st.text(alphabet=FULL, min_size=1, max_size=30), min_size=1, max_size=6),
    st.text(alphabet=FULL, min_size=1, max_size=30),
    st.integers(min_value=1, max_value=8),
)
def test_random_databases_give_the_expected_table(seqs: list[str], query: str, top: int) -> None:
    records = [(f"r{i}", seq if i % 2 == 0 else seq.lower()) for i, seq in enumerate(seqs)]
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".work-") as folder:
        got = run_in_process(Path(folder), fasta_bytes([("q", query)]), fasta_bytes(records), str(top))
    assert got == expected_text(query, records, top)


def test_ties_keep_database_order_and_top_cuts() -> None:
    db = [("z", "WW"), ("a", "WWW"), ("m", "WW"), ("n", "WWWW")]
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".work-") as folder:
        text = run_in_process(Path(folder), fasta_bytes([("q", "WWW")]), fasta_bytes(db), "10")
        assert text == "rank\tid\tscore\n1\ta\t33\n2\tn\t33\n3\tz\t22\n4\tm\t22\n"
        cut = run_in_process(Path(folder), fasta_bytes([("q", "WWW")]), fasta_bytes(db), "2")
        assert cut == "rank\tid\tscore\n1\ta\t33\n2\tn\t33\n"


def test_zero_scores_are_left_out() -> None:
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".work-") as folder:
        none = run_in_process(Path(folder), b">q\nW\n", b">p\nP\n", "3")
        assert none == HEADER
        some = run_in_process(Path(folder), b">q\nW\n", b">p\nP\n>w\nW\n", "3")
        assert some == "rank\tid\tscore\n1\tw\t11\n"


def test_exact_large_score() -> None:
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".work-") as folder:
        text = run_in_process(Path(folder), b">q\n" + b"W" * 600 + b"\n", b">x\n" + b"W" * 600 + b"\n", "1")
    assert text == "rank\tid\tscore\n1\tx\t6600\n"


def test_example_output_exact_on_stdout() -> None:
    result = run_cli(str(EXAMPLE / "query.fasta"), str(EXAMPLE / "database.fasta"), "2")
    assert result.returncode == 0
    assert result.stdout == (EXAMPLE / "expected.txt").read_bytes()
    assert result.stderr == b""


# ---- C7: input layout ----------------------------------------------------------------------------

@pytest.mark.parametrize("query,database", [
    (b">q\r\nWW\r\n", b">x\r\nWW\r\n"),
    (b">q\nWW", b">x\nWW"),
    (b">q\nww\n", b">x\nWW\n"),
    (b">q\nWW\n", b"\n>x\n\nWW\n\n>y\n\nCC"),
    (b">q\nWW\n", b">x some words\nWW\n"),
    (b">q\nWW\n", b">x\tdesc\nWW\n"),
])
def test_layout_variants_are_read_the_same(query: bytes, database: bytes) -> None:
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".work-") as folder:
        text = run_in_process(Path(folder), query, database, "5")
    assert text.startswith(HEADER)
    assert text.endswith("\n")
    assert "\t" in text.splitlines()[1]
    assert text.splitlines()[1].split("\t")[1] == "x"


def test_u_and_o_score_as_x() -> None:
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".work-") as folder:
        as_x = run_in_process(Path(folder), b">q\nWXW\n", b">x\nWXW\n>y\nWUW\n>z\nWOW\n", "5")
        assert as_x == "rank\tid\tscore\n1\tx\t21\n2\ty\t21\n3\tz\t21\n"


# ---- C8: refusals ---------------------------------------------------------------------------------

BAD_DATABASES = {
    "empty file": b"",
    "only blank lines": b"\n\n",
    "text before first record": b"WW\n>x\nWW\n",
    "empty id": b">\nWW\n",
    "space as id": b"> \nWW\n",
    "empty sequence": b">x\n>y\nWW\n",
    "last record empty": b">x\nWW\n>y\n",
    "repeated id": b">x\nWW\n>x\nCC\n",
    "letter J": b">x\nWWJ\n",
    "digit": b">x\nW1\n",
    "dash": b">x\nW-W\n",
    "space inside sequence": b">x\nW W\n",
    "full stop": b">x\nW.\n",
    "e-acute (not upper-cased to an allowed letter)": ">x\nW\u00e9\n".encode(),
}
BAD_QUERIES = {
    "no records": b"\n",
    "two records": b">a\nWW\n>b\nWW\n",
    "letter J": b">a\nWJ\n",
    "text before record": b"WW\n>a\nWW\n",
}


@pytest.mark.parametrize("name", sorted(BAD_DATABASES))
def test_bad_database_is_refused_on_the_command_line(name: str) -> None:
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".work-") as folder:
        dp = Path(folder) / "d.fa"
        dp.write_bytes(BAD_DATABASES[name])
        result = run_cli(str(EXAMPLE / "query.fasta"), str(dp), "3")
    assert result.returncode != 0
    assert result.stdout == b""
    assert result.stderr.startswith(b"refused: ")
    assert b"Traceback" not in result.stderr


@pytest.mark.parametrize("name", sorted(BAD_QUERIES))
def test_bad_query_is_refused_on_the_command_line(name: str) -> None:
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".work-") as folder:
        qp = Path(folder) / "q.fa"
        qp.write_bytes(BAD_QUERIES[name])
        result = run_cli(str(qp), str(EXAMPLE / "database.fasta"), "3")
    assert result.returncode != 0
    assert result.stdout == b""
    assert result.stderr.startswith(b"refused: ")


@pytest.mark.parametrize("args", [
    [],
    ["one"],
    ["one", "two"],
    ["q", "d", "3", "extra"],
    ["missing.fa", "database.fasta", "3"],
    ["query.fasta", "missing.fa", "3"],
])
def test_wrong_arguments_or_missing_files_are_refused(args: list[str]) -> None:
    fixed = [str(EXAMPLE / a) if a.endswith(".fasta") else a for a in args]
    result = run_cli(*fixed)
    assert result.returncode != 0
    assert result.stdout == b""
    assert result.stderr.startswith(b"refused: ")


# ---- C9: TOP ------------------------------------------------------------------------------------

@pytest.mark.parametrize("top", ["1", "18", "999999999999999999"])
def test_top_accepts_whole_numbers_up_to_18_digits(top: str) -> None:
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".work-") as folder:
        text = run_in_process(Path(folder), b">q\nW\n", b">x\nW\n", top)
    assert text == "rank\tid\tscore\n1\tx\t11\n"


@pytest.mark.parametrize("top", ["0", "-1", "", "1.5", "abc", "+1", " 1", "1e3", "\u0661"])
def test_top_refuses_what_is_not_a_positive_whole_number(top: str) -> None:
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".work-") as folder:
        with pytest.raises(common.Refuse):
            run_in_process(Path(folder), b">q\nW\n", b">x\nW\n", top)


@pytest.mark.xfail(strict=True, reason="common.whole refuses more than 18 digits; the task sets no upper limit")
def test_top_has_no_upper_limit() -> None:
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".work-") as folder:
        text = run_in_process(Path(folder), b">q\nW\n", b">x\nW\n", "1000000000000000000")
    assert text == "rank\tid\tscore\n1\tx\t11\n"


# ---- Known gap: letters that upper() turns into allowed letters ---------------------------------

@pytest.mark.xfail(strict=True, reason="str.upper() maps dotless i to I and sharp s to SS, so they are accepted")
@pytest.mark.parametrize("letter", ["\u0131", "\u00df"])
def test_non_ascii_letters_are_refused(letter: str) -> None:
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".work-") as folder:
        dp = Path(folder) / "d.fa"
        dp.write_bytes(f">x\nW{letter}\n".encode())
        result = run_cli(str(EXAMPLE / "query.fasta"), str(dp), "3")
    assert result.returncode != 0


# ---- C10: speed ------------------------------------------------------------------------------------

def test_400_letters_against_50_proteins_of_400_is_fast() -> None:
    rng = random.Random(7)
    letters = "ARNDCQEGHILKMFPSTWYV"

    def random_seq() -> str:
        return "".join(rng.choice(letters) for _ in range(400))

    with tempfile.TemporaryDirectory(dir=HERE, prefix=".work-") as folder:
        qp = Path(folder) / "q.fa"
        dp = Path(folder) / "d.fa"
        qp.write_bytes(fasta_bytes([("q", random_seq())]))
        dp.write_bytes(fasta_bytes([(f"p{i}", random_seq()) for i in range(50)]))
        start = time.monotonic()
        result = run_cli(str(qp), str(dp), "10")
        elapsed = time.monotonic() - start
    assert result.returncode == 0
    assert result.stdout.startswith(HEADER.encode())
    assert elapsed < 20, elapsed
