"""Checks for properties V1 to V6 of P05. Run through ./verify.

Exhaustive parts cover every input up to a stated size. Random parts (hypothesis) add samples beyond that.
Reads of the two FASTA files are replaced by in-memory strings for the exhaustive parts only; the real
reader is used in the file-based tests at the end.
"""

import itertools
import subprocess
import sys
from pathlib import Path

from hypothesis import given, settings
from hypothesis import strategies as st

import app
import common

HERE = Path(__file__).resolve().parent
HEADER = "codon\treference\tsample\tchange\teffect"
ORDER = "TCAG"
TABLE = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
STOPS = {"TAA", "TAG", "TGA"}
CODONS = ["".join(p) for p in itertools.product("ACGT", repeat=3)]
NON_STOPS = [c for c in CODONS if c not in STOPS]


def aa_of(codon: str) -> str:
    """Standard genetic code, written here independently of common.py."""
    i = 0
    for letter in codon:
        i = 4 * i + ORDER.index(letter)
    return TABLE[i]


assert {c for c in CODONS if aa_of(c) == "*"} == STOPS
assert aa_of("ATG") == "M" and aa_of("TGG") == "W" and aa_of("CGA") == "R" and aa_of("AAA") == "K"


def valid_gene(seq: str) -> bool:
    if len(seq) == 0 or len(seq) % 3 != 0 or not seq.startswith("ATG"):
        return False
    codons = [seq[i : i + 3] for i in range(0, len(seq), 3)]
    return codons[-1] in STOPS and not any(c in STOPS for c in codons[:-1])


def effect(index: int, before: str, after: str) -> str:
    """Spec V4, index counted from 0."""
    if index == 0:
        return "start_lost"
    if before == after:
        return "synonymous"
    if after == "*":
        return "nonsense"
    if before == "*":
        return "stop_lost"
    return "missense"


def expected_rows(ref: str, sample: str) -> list[tuple[int, str, str, str, str]]:
    rows = []
    for i in range(len(ref) // 3):
        rc, sc = ref[3 * i : 3 * i + 3], sample[3 * i : 3 * i + 3]
        if rc == sc:
            continue
        ra, sa = aa_of(rc), aa_of(sc)
        rows.append((i + 1, rc, sc, f"{ra}{i + 1}{sa}", effect(i, ra, sa)))
    return rows


# In-memory reads for the exhaustive and random parts.
FAKE: dict[str, str] = {}
REAL_READ = common.read_fasta


def fake_read(path: str, letters: str) -> list[common.Record]:
    if path in FAKE:
        return [common.Record(id="x", seq=FAKE[path])]
    return REAL_READ(path, letters)


common.read_fasta = fake_read


def run(ref: str, sample: str) -> str:
    FAKE["ref"] = ref
    FAKE["sample"] = sample
    return app.answer(["ref", "sample"])


def check_pair(ref: str, sample: str) -> None:
    """V1 to V4 for one valid reference and one sample of the same length."""
    out = run(ref, sample)
    rows = out.split("\n")
    assert rows[-1] == "", f"output must end in newline: {ref} {sample}"
    rows = rows[:-1]
    want = expected_rows(ref, sample)
    if ref == sample:  # V1
        assert out == HEADER + "\n", f"V1 {ref}"
        return
    assert rows[0] == HEADER, f"header {ref} {sample}"
    got = [r.split("\t") for r in rows[1:]]
    # V2: exactly the differing codons, in order
    assert [int(g[0]) for g in got] == [w[0] for w in want], f"V2 {ref} {sample}"
    # V3: reported sample codons rebuild the sample
    codons = [ref[3 * i : 3 * i + 3] for i in range(len(ref) // 3)]
    for g in got:
        codons[int(g[0]) - 1] = g[2]
    assert "".join(codons) == sample, f"V3 {ref} {sample}"
    # V4 and the rest of the row
    assert [tuple(g) for g in got] == [(str(w[0]), w[1], w[2], w[3], w[4]) for w in want], (
        f"V4 {ref} {sample}"
    )


def valid_refs(max_codons: int) -> list[str]:
    refs = []
    for k in range(2, max_codons + 1):
        for middle in itertools.product(NON_STOPS, repeat=k - 2):
            for stop in sorted(STOPS):
                refs.append("ATG" + "".join(middle) + stop)
    return refs


def samples_for(ref: str) -> list[str]:
    """All samples for references of 2 codons; for 3 codons, every single-codon change, and every
    combination where each codon is kept or set to ATG, TAA or TGG."""
    n = len(ref) // 3
    codons = [ref[3 * i : 3 * i + 3] for i in range(n)]
    out: set[str] = set()
    if n == 2:
        out.update("".join(p) for p in itertools.product(CODONS, repeat=2))
    for j in range(n):
        for c in CODONS:
            changed = codons.copy()
            changed[j] = c
            out.add("".join(changed))
    options = [sorted({codons[i], "ATG", "TAA", "TGG"}) for i in range(n)]
    out.update("".join(p) for p in itertools.product(*options))
    return sorted(out)


def test_v1_to_v4_all_references_up_to_3_codons_identical_sample() -> None:
    for ref in valid_refs(4):
        assert run(ref, ref) == HEADER + "\n", ref


def test_v2_v3_v4_exhaustive_samples_up_to_3_codons() -> None:
    for ref in valid_refs(3):
        for sample in samples_for(ref):
            check_pair(ref, sample)


def test_v5_reference_accepted_exactly_when_valid_for_lengths_up_to_9() -> None:
    for n in range(10):
        for letters in itertools.product("ACGT", repeat=n):
            seq = "".join(letters)
            try:
                app.check_gene(seq)
                accepted = True
            except common.Refuse:
                accepted = False
            assert accepted == valid_gene(seq), seq


def test_v5_end_to_end_reference_checks_for_lengths_up_to_6() -> None:
    for n in range(7):
        for letters in itertools.product("ACGT", repeat=n):
            seq = "".join(letters)
            if valid_gene(seq):
                assert run(seq, seq) == HEADER + "\n", seq
            else:
                try:
                    run(seq, seq)
                except common.Refuse:
                    continue
                raise AssertionError(f"V5 accepted invalid reference {seq!r}")


def test_v6_sample_of_other_length_is_refused() -> None:
    for ref in ["ATGTAA", "ATGAAATAA"]:
        for n in range(9):
            if n == len(ref):
                continue
            for letters in itertools.product("ACGT", repeat=n):
                try:
                    run(ref, "".join(letters))
                except common.Refuse:
                    continue
                raise AssertionError(f"V6 accepted length {n} against {ref}")


@settings(max_examples=300, deadline=None, database=None)
@given(data=st.data())
def test_random_genes_and_mutations(data: st.DataObject) -> None:
    middle = data.draw(st.lists(st.sampled_from(NON_STOPS), min_size=0, max_size=40))
    stop = data.draw(st.sampled_from(sorted(STOPS)))
    ref = "ATG" + "".join(middle) + stop
    n = len(ref) // 3
    changes = data.draw(st.dictionaries(st.integers(0, 60), st.sampled_from(CODONS), max_size=12))
    codons = [ref[3 * i : 3 * i + 3] for i in range(n)]
    for position, codon in changes.items():
        if position < n:
            codons[position] = codon
    check_pair(ref, "".join(codons))


@settings(max_examples=300, deadline=None, database=None)
@given(data=st.data())
def test_random_length_mismatch_refused(data: st.DataObject) -> None:
    ref = "ATG" + "".join(data.draw(st.lists(st.sampled_from(NON_STOPS), max_size=10))) + "TAA"
    sample = data.draw(st.text(alphabet="ACGT", min_size=0, max_size=80))
    if len(sample) == len(ref):
        return
    try:
        run(ref, sample)
    except common.Refuse:
        return
    raise AssertionError("V6 accepted a sample of another length")


def test_example_files_through_program() -> None:
    example = HERE / "example"
    done = subprocess.run(
        [sys.executable, str(HERE / "app.py"), str(example / "reference.fasta"), str(example / "sample.fasta")],
        capture_output=True,
        text=True,
        cwd=HERE,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    assert done.stdout == (example / "expected.txt").read_text(encoding="utf-8")


def test_refusal_prints_nothing_on_stdout() -> None:
    example = HERE / "example"
    done = subprocess.run(
        [sys.executable, str(HERE / "app.py"), str(example / "reference.fasta"), str(HERE / "no-such-file.fasta")],
        capture_output=True,
        text=True,
        cwd=HERE,
        check=False,
    )
    assert done.returncode != 0 and done.stdout == ""


def test_long_genes_one_change_at_each_position_and_all_changed() -> None:
    """Genes of 2 to 60 codons. Each position changed alone, and all positions changed at once."""
    for n in range(2, 61):
        codons = ["ATG"] + [NON_STOPS[(7 * k) % len(NON_STOPS)] for k in range(n - 2)] + ["TAA"]
        ref = "".join(codons)
        for j in range(n):
            for new in ["TGG", "TAA", "ATG"]:
                changed = codons.copy()
                changed[j] = new
                check_pair(ref, "".join(changed))
        check_pair(ref, "".join("TGG" if j > 0 else "ATG" for j in range(n)))
