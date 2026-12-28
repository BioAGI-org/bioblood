"""Checks for properties V1 to V6 of P01 (see PROPERTIES.md).

V1 and V2 are checked exhaustively on short lists, and on longer lists
with qualities taken from the values that matter to the limit, then at random.
V3 is checked exhaustively on a range of integers.
V4 to V6 are checked at random on whole files, and against a separate
reference model of TASK.md.
"""

import itertools
import tempfile
from pathlib import Path

from hypothesis import given, settings, strategies as st

import app

HERE = Path(__file__).resolve().parent
QMAX = 93
LIMITS = range(0, QMAX + 1)
QUAL_CHARS = "".join(chr(c) for c in range(33, 127))  # '!' (0) to '~' (93)
NAMES = ["reads_in", "reads_kept", "bases_in", "bases_kept", "mean_quality", "gc_percent"]


def trimmed_ok(quality: list[int], limit: int) -> None:
    end = app.trimmed_length(quality, limit)
    assert 0 <= end <= len(quality), ("V1", quality, limit, end)
    if end > 0:
        assert quality[end - 1] >= limit, ("V2 kept", quality, limit, end)
    assert all(q < limit for q in quality[end:]), ("V2 removed", quality, limit, end)


def test_v1_v2_every_list_up_to_length_2():
    for limit in LIMITS:
        for n in range(3):
            for quality in itertools.product(range(QMAX + 1), repeat=n):
                trimmed_ok(list(quality), limit)


def test_v1_v2_lists_of_length_3_to_6():
    for limit in LIMITS:
        values = sorted({0, max(limit - 1, 0), limit, QMAX})
        for n in range(3, 7):
            for quality in itertools.product(values, repeat=n):
                trimmed_ok(list(quality), limit)


@settings(max_examples=2000, deadline=None, database=None)
@given(st.lists(st.integers(0, QMAX), max_size=300), st.integers(0, QMAX))
def test_v1_v2_random(quality, limit):
    trimmed_ok(quality, limit)


def test_v3_ratio_na_exactly_when_bottom_is_zero():
    for top in range(-200, 201):
        for bottom in range(-200, 201):
            text = app.ratio(top, bottom)
            assert (text == "NA") == (bottom == 0), (top, bottom, text)


READ = st.integers(1, 15).flatmap(
    lambda n: st.tuples(
        st.text(alphabet="ACGTNacgtn", min_size=n, max_size=n),
        st.text(alphabet=QUAL_CHARS, min_size=n, max_size=n),
    )
)
READS = st.lists(READ, min_size=1, max_size=8)
GC_READS = st.lists(
    st.integers(1, 15).flatmap(
        lambda n: st.tuples(
            st.text(alphabet="GCgc", min_size=n, max_size=n),
            st.text(alphabet=QUAL_CHARS, min_size=n, max_size=n),
        )
    ),
    min_size=1,
    max_size=8,
)


def run(reads: list[tuple[str, str]], min_quality: int, min_length: int) -> dict[str, str]:
    text = "".join(f"@r{i}\n{seq}\n+\n{qual}\n" for i, (seq, qual) in enumerate(reads))
    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        path = Path(folder, "reads.fastq")
        path.write_text(text, encoding="utf-8")
        out = app.answer([str(path), str(min_quality), str(min_length)])
    lines = out.splitlines()
    assert [line.split("\t")[0] for line in lines] == NAMES, out
    assert out.endswith("\n") and all(line.count("\t") == 1 for line in lines), out
    return dict(line.split("\t") for line in lines)


def reference(reads: list[tuple[str, str]], min_quality: int, min_length: int) -> dict[str, str]:
    """An independent model of TASK.md, used to compare whole outputs."""
    kept = bases_kept = total = gc = known = 0
    for seq, qual in reads:
        numbers = [ord(c) - 33 for c in qual]
        end = len(numbers)
        while end > 0 and numbers[end - 1] < min_quality:
            end -= 1
        if end < min_length:
            continue
        kept += 1
        bases_kept += end
        total += sum(numbers[:end])
        kept_seq = seq.upper()[:end]
        gc += kept_seq.count("G") + kept_seq.count("C")
        known += sum(kept_seq.count(b) for b in "ACGT")
    return {
        "reads_in": str(len(reads)),
        "reads_kept": str(kept),
        "bases_in": str(sum(len(s) for s, _ in reads)),
        "bases_kept": str(bases_kept),
        "mean_quality": "NA" if bases_kept == 0 else f"{total / bases_kept:.2f}",
        "gc_percent": "NA" if known == 0 else f"{100 * gc / known:.2f}",
    }


@settings(max_examples=300, deadline=None, database=None)
@given(READS, st.integers(0, QMAX), st.integers(1, 20))
def test_reference_agreement(reads, min_quality, min_length):
    assert run(reads, min_quality, min_length) == reference(reads, min_quality, min_length)


@settings(max_examples=300, deadline=None, database=None)
@given(READS)
def test_v4_nothing_dropped_with_zero_and_one(reads):
    got = run(reads, 0, 1)
    assert got["reads_kept"] == got["reads_in"] == str(len(reads))
    assert got["bases_kept"] == got["bases_in"] == str(sum(len(s) for s, _ in reads))


@settings(max_examples=300, deadline=None, database=None)
@given(READS, st.integers(0, QMAX), st.integers(0, QMAX), st.integers(1, 20), st.integers(1, 20))
def test_v5_raising_limits_never_raises_kept(reads, q1, q2, l1, l2):
    q_lo, q_hi = sorted([q1, q2])
    l_lo, l_hi = sorted([l1, l2])
    base = run(reads, q_lo, l_lo)
    for q, length in [(q_hi, l_lo), (q_lo, l_hi), (q_hi, l_hi)]:
        more = run(reads, q, length)
        assert int(more["reads_kept"]) <= int(base["reads_kept"]), (q, length)
        assert int(more["bases_kept"]) <= int(base["bases_kept"]), (q, length)


@settings(max_examples=300, deadline=None, database=None)
@given(READS, st.integers(0, QMAX), st.integers(1, 20))
def test_v6_gc_percent_is_a_percentage(reads, min_quality, min_length):
    gc = run(reads, min_quality, min_length)["gc_percent"]
    if gc == "NA":
        return
    assert len(gc.split(".")[1]) == 2, gc
    assert 0 <= float(gc) <= 100, gc


@settings(max_examples=300, deadline=None, database=None)
@given(GC_READS, st.integers(0, QMAX), st.integers(1, 20))
def test_v6_all_gc_gives_100(reads, min_quality, min_length):
    got = run(reads, min_quality, min_length)
    expected = "NA" if got["reads_kept"] == "0" else "100.00"
    assert got["gc_percent"] == expected, got


def test_example_matches_expected():
    out = app.answer([str(HERE / "example" / "reads.fastq"), "20", "5"])
    assert out == (HERE / "example" / "expected.txt").read_text(encoding="utf-8")
