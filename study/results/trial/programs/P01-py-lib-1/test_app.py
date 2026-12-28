import subprocess
from pathlib import Path

from hypothesis import given, settings, strategies as st

HERE = Path(__file__).resolve().parent
RUN = str(HERE / "run")


def go(tmp_path, text, *args, raw=False):
    f = tmp_path / "reads.fastq"
    f.write_bytes(text if raw else text.encode())
    return subprocess.run([RUN, str(f), *args], capture_output=True)


def refused(p):
    return p.returncode != 0 and p.stdout == b"" and p.stderr.strip() != b"" and b"Traceback" not in p.stderr


def test_example_matches_expected():
    p = subprocess.run([RUN, "example/reads.fastq", "20", "5"], cwd=HERE, capture_output=True, text=True)
    assert p.returncode == 0
    assert p.stdout == (HERE / "example" / "expected.txt").read_text()


def test_crlf_and_no_final_newline(tmp_path):
    p = go(tmp_path, "@r\r\nACGT\r\n+\r\nIIII", "0", "1")
    assert p.returncode == 0 and b"reads_in\t1\n" in p.stdout


def test_one_trailing_blank_line_ok_two_refused(tmp_path):
    assert go(tmp_path, "@r\nACGT\n+\nIIII\n\n", "0", "1").returncode == 0
    p = go(tmp_path, "@r\nACGT\n+\nIIII\n\n\n", "0", "1")
    assert refused(p)


def test_gc_na_when_only_n(tmp_path):
    p = go(tmp_path, "@r\nNNNN\n+\nIIII\n", "0", "1")
    assert p.stdout.endswith(b"gc_percent\tNA\n")


def test_nothing_kept_gives_na(tmp_path):
    p = go(tmp_path, "@r\nACGT\n+\nIIII\n", "50", "1")
    assert p.stdout == b"reads_in\t1\nreads_kept\t0\nbases_in\t4\nbases_kept\t0\nmean_quality\tNA\ngc_percent\tNA\n"


def test_refusals(tmp_path):
    good = "@r\nACGT\n+\nIIII\n"
    cases = [
        (go(tmp_path, good, "94", "1")),
        (go(tmp_path, good, "-1", "1")),
        (go(tmp_path, good, "0", "0")),
        (go(tmp_path, good, "+5", "1")),
        (go(tmp_path, good, "0")),
        (go(tmp_path, "", "0", "1")),
        (go(tmp_path, "@r\nACGT\n+\nIII\n", "0", "1")),
        (go(tmp_path, "@r\nACGT\n+\n", "0", "1")),
        (go(tmp_path, "@r\nACGX\n+\nIIII\n", "0", "1")),
        (go(tmp_path, "@r\nACGT\n+\nII I\n", "0", "1")),
        (go(tmp_path, "@r\nACGT\n\n+\nIIII\n", "0", "1")),
        (go(tmp_path, "@\nACGT\n+\nIIII\n", "0", "1")),
        (go(tmp_path, b"@r\xff\nACGT\n+\nIIII\n", "0", "1", raw=True)),
        (subprocess.run([RUN, str(tmp_path / "missing.fq"), "0", "1"], capture_output=True)),
        (subprocess.run([RUN, str(tmp_path), "0", "1"], capture_output=True)),
    ]
    for p in cases:
        assert refused(p), p


BASE = st.sampled_from("ACGTNacgtn")


@settings(max_examples=60, deadline=None)
@given(
    reads=st.lists(
        st.tuples(st.text(BASE, min_size=1, max_size=20), st.lists(st.integers(0, 93), min_size=1, max_size=20)),
        min_size=1, max_size=8,
    ),
    min_q=st.integers(0, 93),
    min_len=st.integers(1, 25),
)
def test_random_valid_input_is_summarised(tmp_path_factory, reads, min_q, min_len):
    tmp = tmp_path_factory.mktemp("h")
    lines = []
    for i, (seq, quals) in enumerate(reads):
        quals = (quals * 20)[: len(seq)]
        qual = "".join(chr(33 + q) for q in quals)
        lines += [f"@r{i}", seq, "+", qual]
    p = go(tmp, "\n".join(lines) + "\n", str(min_q), str(min_len))
    assert p.returncode == 0, p.stderr
    rows = [line.split("\t") for line in p.stdout.decode().splitlines()]
    assert [r[0] for r in rows] == ["reads_in", "reads_kept", "bases_in", "bases_kept", "mean_quality", "gc_percent"]
    vals = dict(rows)
    assert int(vals["reads_in"]) == len(reads)
    assert 0 <= int(vals["reads_kept"]) <= len(reads)
    assert int(vals["bases_kept"]) <= int(vals["bases_in"])
