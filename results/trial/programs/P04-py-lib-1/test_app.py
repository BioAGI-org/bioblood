import os
import random
import subprocess
import sys
import time

import pytest
from hypothesis import given, settings, strategies as st

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import app  # noqa: E402

RUN = os.path.join(HERE, "run")
LETTERS = app.ALPHABET


def ref_score(q, s):
    """Plain Gotoh local alignment, independent of Biopython."""
    M = app.MATRIX
    n, m = len(q), len(s)
    NEG = -10**9
    H = [0] * (m + 1)
    F = [NEG] * (m + 1)
    best = 0
    for i in range(1, n + 1):
        Hprev_diag = 0
        Hcur = [0] * (m + 1)
        E = NEG
        for j in range(1, m + 1):
            E = max(E - 1, Hcur[j - 1] - 11)
            F[j] = max(F[j] - 1, H[j] - 11)
            h = max(0, E, F[j], Hprev_diag + M[q[i - 1], s[j - 1]])
            Hprev_diag = H[j]
            Hcur[j] = h
            best = max(best, h)
        H = Hcur
    return int(best)


def run_cli(*args):
    return subprocess.run([RUN, *args], capture_output=True, text=True, timeout=120)


def write(tmp_path, name, text):
    p = tmp_path / name
    p.write_bytes(text.encode())
    return str(p)


def test_matrix_loaded():
    assert app.MATRIX["A", "A"] == 4
    assert app.MATRIX["W", "W"] == 11
    assert app.MATRIX["*", "*"] == 1
    assert app.MATRIX["A", "*"] == -4


def test_example_matches_expected():
    ex = os.path.join(HERE, "example")
    r = run_cli(os.path.join(ex, "query.fasta"), os.path.join(ex, "database.fasta"), "2")
    assert r.returncode == 0
    with open(os.path.join(ex, "expected.txt")) as fh:
        assert r.stdout == fh.read()


def test_gap_costs_match_reference():
    # one gap of length k must cost 10 + k: aligning these only pays with the right gap cost
    a = "WWWWWWWWWW" + "G" * 3 + "WWWWWWWWWW"
    b = "WWWWWWWWWW" + "WWWWWWWWWW"
    assert app.make_aligner().score(a, b) == max(ref_score(a, b), 0)
    assert int(round(app.make_aligner().score(a, b))) == ref_score(a, b)


@settings(max_examples=150, deadline=None)
@given(st.text(alphabet=LETTERS[:23], min_size=1, max_size=25),
       st.text(alphabet=LETTERS[:23], min_size=1, max_size=25))
def test_scores_match_reference(q, s):
    got = int(round(app.make_aligner().score(q, s)))
    assert got == ref_score(q, s)


def test_random_scores_match_reference():
    rng = random.Random(1)
    for _ in range(200):
        q = "".join(rng.choice(LETTERS[:23]) for _ in range(rng.randint(1, 40)))
        s = "".join(rng.choice(LETTERS[:23]) for _ in range(rng.randint(1, 40)))
        assert int(round(app.make_aligner().score(q, s))) == ref_score(q, s)


def test_timing_400_by_50(tmp_path):
    rng = random.Random(7)
    q = "".join(rng.choice(LETTERS[:20]) for _ in range(400))
    db = "".join(f">p{i}\n" + "".join(rng.choice(LETTERS[:20]) for _ in range(400)) + "\n"
                 for i in range(50))
    qf = write(tmp_path, "q.fa", f">query\n{q}\n")
    df = write(tmp_path, "db.fa", db)
    t = time.time()
    r = run_cli(qf, df, "10")
    assert r.returncode == 0
    assert time.time() - t < 20


@pytest.mark.parametrize("args", [
    [],
    ["only_one"],
    ["a", "b", "c", "d"],
    ["missing.fa", "missing2.fa", "1"],
])
def test_wrong_arguments_refused(args):
    r = run_cli(*args)
    assert r.returncode != 0 and r.stdout == "" and r.stderr.strip() and "Traceback" not in r.stderr


@pytest.mark.parametrize("top", ["0", "-1", "2.5", "abc", "", " 3", "1e3"])
def test_bad_top_refused(tmp_path, top):
    qf = write(tmp_path, "q.fa", ">q\nACDE\n")
    df = write(tmp_path, "d.fa", ">d\nACDE\n")
    r = run_cli(qf, df, top)
    assert r.returncode != 0 and r.stdout == "" and "Traceback" not in r.stderr


BAD_FASTA = {
    "empty": "",
    "no_records": "\n\n",
    "text_before": "junk\n>a\nACD\n",
    "empty_id": ">\nACD\n",
    "space_id": "> \nACD\n",
    "empty_seq": ">a\n>b\nACD\n",
    "dup_id": ">a\nACD\n>a\nKKK\n",
    "bad_letter": ">a\nAC1D\n",
    "space_in_seq": ">a\nAC D\n",
    "cr_inside": ">a\nAC\rD\n",
    "non_utf8": b">a\n\xff\n",
}


@pytest.mark.parametrize("name", list(BAD_FASTA))
def test_bad_database_refused(tmp_path, name):
    content = BAD_FASTA[name]
    qf = write(tmp_path, "q.fa", ">q\nACDE\n")
    p = tmp_path / "db.fa"
    p.write_bytes(content if isinstance(content, bytes) else content.encode())
    r = run_cli(qf, str(p), "3")
    assert r.returncode != 0 and r.stdout == "" and "Traceback" not in r.stderr


@pytest.mark.parametrize("qtext", [">a\nAC\n>b\nDE\n", "ACDE\n", ">a\nACD1\n"])
def test_bad_query_refused(tmp_path, qtext):
    qf = write(tmp_path, "q.fa", qtext)
    df = write(tmp_path, "d.fa", ">d\nACDE\n")
    r = run_cli(qf, df, "3")
    assert r.returncode != 0 and r.stdout == ""


def test_ids_and_ranks_and_ties(tmp_path):
    qf = write(tmp_path, "q.fa", ">Q\nacdefg\n")
    df = write(tmp_path, "d.fa", ">x1 desc\nACDEFG\r\n>zero\nWWWW\n>x2\nACDEFG\n>x3\n\nUUUU\n")
    r = run_cli(qf, df, "10")
    lines = r.stdout.splitlines()
    assert r.returncode == 0
    assert lines[0] == "rank\tid\tscore"
    # ACDEFG matches itself exactly (x1, x2 tie, file order kept);
    # W scores +1 against F, so "zero" (WWWW) is a hit; UUUU (X) scores 0 and is left out.
    q = "ACDEFG"
    expect = {"x1": ref_score(q, "ACDEFG"), "x2": ref_score(q, "ACDEFG"),
              "zero": ref_score(q, "WWWW"), "x3": ref_score(q, "XXXX")}
    assert expect["x3"] == 0 and expect["zero"] > 0
    assert lines[1:] == [f"1\tx1\t{expect['x1']}", f"2\tx2\t{expect['x2']}",
                         f"3\tzero\t{expect['zero']}"]


def test_no_hits_prints_header_only(tmp_path):
    qf = write(tmp_path, "q.fa", ">Q\nW\n")
    df = write(tmp_path, "d.fa", ">d\nDDDD\n")
    r = run_cli(qf, df, "3")
    assert r.returncode == 0 and r.stdout == "rank\tid\tscore\n"


def test_top_limits_hits(tmp_path):
    qf = write(tmp_path, "q.fa", ">Q\nACDEFG\n")
    df = write(tmp_path, "d.fa", "".join(f">p{i}\nACDEFG\n" for i in range(5)))
    r = run_cli(qf, df, "2")
    assert len(r.stdout.splitlines()) == 3


def test_last_line_without_newline_and_uo(tmp_path):
    qf = write(tmp_path, "q.fa", ">Q\nUOU")
    df = write(tmp_path, "d.fa", ">d\nXXX")
    r = run_cli(qf, df, "1")
    assert r.returncode == 0
    assert r.stdout == "rank\tid\tscore\n"  # X vs X scores -1, so no hit
