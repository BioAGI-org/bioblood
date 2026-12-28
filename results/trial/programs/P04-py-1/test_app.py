import functools
import os
import subprocess
import sys

import pytest
from hypothesis import given, settings, strategies as st

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import app  # noqa: E402

RUN = os.path.join(HERE, "run")
EXAMPLE = os.path.join(HERE, "example")


def cli(*args):
    return subprocess.run([RUN, *args], capture_output=True, text=True, cwd="/")


def write(tmp_path, name, text, newline=b"\n"):
    path = tmp_path / name
    path.write_bytes(text.encode() if isinstance(text, str) else text)
    return str(path)


def refused(result):
    assert result.returncode != 0
    assert result.stdout == ""
    assert result.stderr.strip() != ""
    assert "Traceback" not in result.stderr


# ---------- reference: exhaustive affine alignment, independent of app.py ----------

def brute_global(a, b):
    """Best global alignment score with gap run costs 11 (first) and 1 (each further)."""
    @functools.lru_cache(maxsize=None)
    def f(i, j, last):
        if i == len(a) and j == len(b):
            return 0
        best = None
        if i < len(a) and j < len(b):
            v = app.MATRIX[a[i]][b[j]] + f(i + 1, j + 1, "M")
            best = v
        if i < len(a):
            cost = 1 if last == "D" else 11
            v = -cost + f(i + 1, j, "D")
            best = v if best is None or v > best else best
        if j < len(b):
            cost = 1 if last == "I" else 11
            v = -cost + f(i, j + 1, "I")
            best = v if best is None or v > best else best
        return best
    return f(0, 0, None)


def brute_local(q, t):
    best = 0
    for i1 in range(len(q)):
        for i2 in range(i1 + 1, len(q) + 1):
            for j1 in range(len(t)):
                for j2 in range(j1 + 1, len(t) + 1):
                    best = max(best, brute_global(q[i1:i2], t[j1:j2]))
    return best


AA = "ARNDCWYHGKX"


@settings(max_examples=150, deadline=None)
@given(st.text(alphabet=AA, min_size=1, max_size=6), st.text(alphabet=AA, min_size=1, max_size=6))
def test_score_matches_exhaustive_reference(q, t):
    assert app.best_local_score(q, app.build_profiles(q), t) == brute_local(q, t)


def test_single_gap_costs_eleven():
    # W-W matches 22 with a 1-letter gap (A) costing 11 -> 11; a 2-letter gap costs 12.
    assert app.best_local_score("WAW", app.build_profiles("WAW"), "WW") == 11
    assert brute_local("WAW", "WW") == 11
    # Two long W runs split by a gap of 1 letter: 10*11 + 10*11 - 11 = 209.
    q = "W" * 10 + "A" + "W" * 10
    t = "W" * 10 + "W" * 10
    assert app.best_local_score(q, app.build_profiles(q), t) == 209


def test_exact_big_score():
    q = "W" * 300
    assert app.best_local_score(q, app.build_profiles(q), q) == 300 * 11


def test_example_output(tmp_path):
    r = cli(os.path.join(EXAMPLE, "query.fasta"), os.path.join(EXAMPLE, "database.fasta"), "2")
    assert r.returncode == 0
    assert r.stdout == open(os.path.join(EXAMPLE, "expected.txt")).read()


def test_crlf_no_final_newline_and_lowercase(tmp_path):
    q = write(tmp_path, "q.fa", ">mine desc\r\nheagawghee")
    d = write(tmp_path, "d.fa", ">same\r\nHEAGAWGHEE\r\n>near\r\nPAWHEAE")
    r = cli(q, d, "5")
    assert r.returncode == 0
    assert r.stdout == "rank\tid\tscore\n1\tsame\t62\n2\tnear\t17\n"


def test_no_hits_prints_header_only(tmp_path):
    q = write(tmp_path, "q.fa", ">q\nW\n")
    d = write(tmp_path, "d.fa", ">a\nC\n>b\nD\n")
    r = cli(q, d, "3")
    assert r.returncode == 0
    assert r.stdout == "rank\tid\tscore\n"


def test_ties_keep_database_order_and_top_limit(tmp_path):
    q = write(tmp_path, "q.fa", ">q\nW\n")
    d = write(tmp_path, "d.fa", ">z\nW\n>a\nW\n>m\nW\n>k\nW\n")
    r = cli(q, d, "2")
    assert r.stdout == "rank\tid\tscore\n1\tz\t11\n2\ta\t11\n"


def test_u_and_o_score_as_x(tmp_path):
    # WUW against WXW scores 11 + (-1) + 11 = 21, so U must be scored as X.
    q = write(tmp_path, "q.fa", ">q\nWUW\n")
    d = write(tmp_path, "d.fa", ">x\nWXW\n>o\nWOW\n>w\nWW\n")
    r = cli(q, d, "5")
    assert r.returncode == 0
    assert r.stdout == "rank\tid\tscore\n1\tx\t21\n2\to\t21\n3\tw\t11\n"


def test_stop_symbol_is_an_allowed_letter(tmp_path):
    q = write(tmp_path, "q.fa", ">q\nA*\n")
    d = write(tmp_path, "d.fa", ">a\nA*\n")
    assert cli(q, d, "1").returncode == 0


# ---------- refusals ----------

@pytest.mark.parametrize("args", [
    (),
    ("q.fa",),
    ("q.fa", "d.fa"),
    ("q.fa", "d.fa", "1", "extra"),
])
def test_wrong_argument_count(args):
    refused(cli(*args))


def test_missing_file(tmp_path):
    q = write(tmp_path, "q.fa", ">q\nA\n")
    refused(cli(q, str(tmp_path / "nope.fa"), "1"))


@pytest.mark.parametrize("top", ["0", "-1", "2.0", "+2", "", "abc", "1e3", " 2", "2 "])
def test_bad_top(tmp_path, top):
    q = write(tmp_path, "q.fa", ">q\nA\n")
    d = write(tmp_path, "d.fa", ">a\nA\n")
    refused(cli(q, d, top))


@pytest.mark.parametrize("qtext", [
    ">a\nA\n>b\nA\n",          # two query records
    "",                        # no records
    "\n\n",                    # only blank lines
    "AAA\n>a\nA\n",            # text before first record
    ">\nA\n",                  # empty id
    "> x\nA\n",                # empty id (space right after >)
    ">a\n",                    # empty sequence
    ">a\nA B\n",               # space inside sequence
    ">a\nAZ1\n",               # not a letter in the matrix
    ">a\n@IIIIII\n+\nIIIIII\n", # FASTQ text
])
def test_bad_query_files(tmp_path, qtext):
    q = write(tmp_path, "q.fa", qtext)
    d = write(tmp_path, "d.fa", ">a\nA\n")
    refused(cli(q, d, "1"))


@pytest.mark.parametrize("dtext", [
    ">a\nA\n>a\nC\n",          # duplicate id
    ">a\nA\n\n>a\nC\n",        # duplicate id after blank line
    ">a\nA\n>b\n",             # empty sequence in second record
    ">a\nA\n>b\nAJ\n",         # J is not an amino acid letter here
    "garbage\n>a\nA\n",
])
def test_bad_database_files(tmp_path, dtext):
    q = write(tmp_path, "q.fa", ">q\nA\n")
    d = write(tmp_path, "d.fa", dtext)
    refused(cli(q, d, "1"))


def test_bad_database_refuses_even_if_top_hits_are_fine(tmp_path):
    q = write(tmp_path, "q.fa", ">q\nW\n")
    d = write(tmp_path, "d.fa", ">good\nW\n>bad\nW!\n")
    refused(cli(q, d, "1"))


def test_empty_file_refused(tmp_path):
    q = write(tmp_path, "q.fa", "")
    d = write(tmp_path, "d.fa", ">a\nA\n")
    refused(cli(q, d, "1"))
