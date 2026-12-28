import subprocess
import sys
from pathlib import Path

import pytest
from hypothesis import given, strategies as st

ROOT = Path(__file__).resolve().parent.parent
RUN = ROOT / "run"
sys.path.insert(0, str(ROOT))
import app  # noqa: E402


def run(tmp_path, content, *args, raw=None):
    fq = tmp_path / "reads.fastq"
    fq.write_bytes(raw if raw is not None else content.encode("latin-1"))
    return subprocess.run([str(RUN), str(fq), *args], capture_output=True)


def ok_fastq(*records):
    return "".join(f"@{n}\n{s}\n+\n{q}\n" for n, s, q in records)


def assert_refused(res):
    assert res.returncode != 0
    assert res.stdout == b""
    assert res.stderr.strip() != b""
    assert b"Traceback" not in res.stderr


def test_example_matches_expected():
    res = subprocess.run([str(RUN), "example/reads.fastq", "20", "5"], cwd=ROOT, capture_output=True)
    assert res.returncode == 0
    assert res.stdout == (ROOT / "example" / "expected.txt").read_bytes()


def test_crlf_and_no_final_newline(tmp_path):
    content = "@r1\r\nACGT\r\n+\r\nIIII\r\n@r2\r\nAC\r\n+\r\nII"
    res = run(tmp_path, content, "20", "1")
    assert res.returncode == 0
    assert res.stdout.decode().split("\n")[:2] == ["reads_in\t2", "reads_kept\t2"]


def test_one_trailing_blank_line_allowed(tmp_path):
    assert run(tmp_path, ok_fastq(("r", "ACGT", "IIII")) + "\n", "0", "1").returncode == 0


def test_two_trailing_blank_lines_refused(tmp_path):
    assert_refused(run(tmp_path, ok_fastq(("r", "ACGT", "IIII")) + "\n\n", "0", "1"))


def test_blank_line_in_middle_refused(tmp_path):
    assert_refused(run(tmp_path, "@r\nACGT\n\n+\nIIII\n", "0", "1"))


def test_trims_from_end_only(tmp_path):
    # quals: 'I'=40 ... '#'=2, '!'=0 ; min 20 -> trailing low quals removed, start untouched
    res = run(tmp_path, ok_fastq(("r", "AAAACCCCGGGG", "!!!!IIII!!!!")), "20", "1")
    assert res.stdout.decode().splitlines() == [
        "reads_in\t1", "reads_kept\t1", "bases_in\t12", "bases_kept\t8",
        "mean_quality\t20.00", "gc_percent\t50.00",
    ]


def test_na_when_nothing_kept(tmp_path):
    res = run(tmp_path, ok_fastq(("r", "ACGT", "!!!!")), "1", "1")
    assert res.returncode == 0
    assert res.stdout.decode().splitlines()[1:] == [
        "reads_kept\t0", "bases_in\t4", "bases_kept\t0", "mean_quality\tNA", "gc_percent\tNA"]


def test_gc_na_when_only_n_kept_but_mean_defined(tmp_path):
    res = run(tmp_path, ok_fastq(("r", "NNNN", "IIII")), "0", "1")
    assert res.stdout.decode().splitlines()[4:] == ["mean_quality\t40.00", "gc_percent\tNA"]


def test_lowercase_counts_as_uppercase(tmp_path):
    res = run(tmp_path, ok_fastq(("r", "acgt", "IIII")), "0", "1")
    assert res.stdout.decode().splitlines()[5] == "gc_percent\t50.00"


def test_half_up_rounding():
    from fractions import Fraction
    assert app.round_half_up(Fraction(1, 8)) == "0.13"   # 0.125 -> 0.13
    assert app.round_half_up(Fraction(2, 3)) == "0.67"
    assert app.round_half_up(Fraction(100)) == "100.00"


@pytest.mark.parametrize("q", ["-1", "94", "1.5", "+5", " 5", "", "x", "٥"])
def test_bad_min_quality_refused(tmp_path, q):
    assert_refused(run(tmp_path, ok_fastq(("r", "ACGT", "IIII")), q, "1"))


@pytest.mark.parametrize("length", ["0", "-1", "2.0", "", "abc"])
def test_bad_min_length_refused(tmp_path, length):
    assert_refused(run(tmp_path, ok_fastq(("r", "ACGT", "IIII")), "0", length))


@pytest.mark.parametrize("args", [[], ["0"], ["0", "1", "2"]])
def test_wrong_arg_count_refused(tmp_path, args):
    fq = tmp_path / "r.fastq"
    fq.write_text(ok_fastq(("r", "ACGT", "IIII")))
    res = subprocess.run([str(RUN), *([str(fq)] if args is not None else []), *args], capture_output=True)
    assert_refused(res)


def test_missing_file_refused(tmp_path):
    res = subprocess.run([str(RUN), str(tmp_path / "nope.fastq"), "0", "1"], capture_output=True)
    assert_refused(res)


def test_directory_refused(tmp_path):
    res = subprocess.run([str(RUN), str(tmp_path), "0", "1"], capture_output=True)
    assert_refused(res)


@pytest.mark.parametrize("content", [
    "",                                  # no records
    "\n",                                # no records
    "@r\nACGT\n+\nIII\n",                 # quals too short
    "@r\nACGT\n+\nIIIII\n",               # quals too long
    "@r\nACGT\n+\n",                      # cut short
    "@r\nACGT\n+\nIIII\n@r2\nAC\n+\n",    # second record cut short
    "@r\n\n+\n\n",                        # empty sequence
    "r\nACGT\n+\nIIII\n",                 # header without @
    "@r\nACGT\nX\nIIII\n",                # separator without +
    "@\nACGT\n+\nIIII\n",                 # empty name
    "@r\nACGU\n+\nIIII\n",                # U not allowed
    "@r\nAC GT\n+\nIIIII\n",              # space in sequence
    "@r\nACGT\n+\nIII I\n",               # space in quality
    "@r\nACGT\n+\nIIII\x7f\n",            # quality char out of range
    "@r\nACGT\n+\nIII\xe9\n",             # non-ASCII quality
    "@r\nACGT\n+\nIIII\n\n\n",            # extra blank lines
])
def test_bad_fastq_refused(tmp_path, content):
    assert_refused(run(tmp_path, content, "0", "1"))


def test_no_stdout_on_refusal_after_good_first_record(tmp_path):
    assert_refused(run(tmp_path, ok_fastq(("a", "ACGT", "IIII"), ("b", "AC", "I")), "0", "1"))


def test_duplicate_names_allowed(tmp_path):
    assert run(tmp_path, ok_fastq(("a", "ACGT", "IIII"), ("a", "ACGT", "IIII")), "0", "1").returncode == 0


@given(
    seq=st.text(alphabet="ACGTNacgtn", min_size=1, max_size=40),
    quals=st.lists(st.integers(0, 93), min_size=1, max_size=40),
    min_q=st.integers(0, 93),
)
def test_trim_property(seq, quals, min_q):
    n = min(len(seq), len(quals))
    seq, quals = seq[:n], quals[:n]
    kept = app.trim_and_filter([(seq.upper(), quals)], min_q, 1)
    if not kept:
        assert quals[n - 1] < min_q
        return
    k_seq, k_quals = kept[0]
    assert k_seq == seq.upper()[:len(k_seq)]
    assert k_quals == quals[:len(k_quals)]
    if len(k_quals) < n:
        assert quals[len(k_quals)] < min_q       # stopped at a read that is not below MIN
    assert len(k_quals) == 0 or k_quals[-1] >= min_q
