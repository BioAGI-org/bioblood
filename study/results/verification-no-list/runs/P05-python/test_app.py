"""Checks for app.py. The expected answers come from the task text, written here independently of app.py."""

import itertools
import subprocess
import sys
import tempfile
from pathlib import Path

from hypothesis import given, settings, strategies as st

import app
import common

HERE = Path(__file__).resolve().parent

# The standard genetic code, written codon by codon from the task's rules.
CODE = {
    "F": "TTT TTC", "L": "TTA TTG CTT CTC CTA CTG", "I": "ATT ATC ATA", "M": "ATG",
    "V": "GTT GTC GTA GTG", "S": "TCT TCC TCA TCG AGT AGC", "P": "CCT CCC CCA CCG",
    "T": "ACT ACC ACA ACG", "A": "GCT GCC GCA GCG", "Y": "TAT TAC", "*": "TAA TAG TGA",
    "H": "CAT CAC", "Q": "CAA CAG", "N": "AAT AAC", "K": "AAA AAG", "D": "GAT GAC",
    "E": "GAA GAG", "C": "TGT TGC", "W": "TGG", "R": "CGT CGC CGA CGG AGA AGG",
    "G": "GGT GGC GGA GGG",
}
TABLE = {codon: aa for aa, codons in CODE.items() for codon in codons.split()}
assert len(TABLE) == 64
STOPS = {"TAA", "TAG", "TGA"}
SENSE = sorted(c for c, aa in TABLE.items() if aa != "*")
ALL = sorted(TABLE)


def gene_ok(seq: str) -> bool:
    """The task's rule R2, for a sequence of ACGT letters."""
    if len(seq) == 0 or len(seq) % 3 != 0 or not seq.startswith("ATG"):
        return False
    codons = [seq[i : i + 3] for i in range(0, len(seq), 3)]
    if codons[-1] not in STOPS:
        return False
    return not any(codon in STOPS for codon in codons[:-1])


def expected_text(ref: str, sample: str) -> str:
    """The task's rules R4 to R7, for a valid reference and a sample of the same length."""
    lines = ["codon\treference\tsample\tchange\teffect"]
    for i in range(len(ref) // 3):
        old, new = ref[3 * i : 3 * i + 3], sample[3 * i : 3 * i + 3]
        if old == new:
            continue
        before, after = TABLE[old], TABLE[new]
        if i == 0:
            effect = "start_lost"
        elif before == after:
            effect = "synonymous"
        elif after == "*":
            effect = "nonsense"
        elif before == "*":
            effect = "stop_lost"
        else:
            effect = "missense"
        lines.append(f"{i + 1}\t{old}\t{new}\t{before}{i + 1}{after}\t{effect}")
    return "\n".join(lines) + "\n"


def refuses_gene(seq: str) -> bool:
    try:
        app.check_gene(seq)
    except common.Refuse:
        return True
    return False


def write_pair(folder: Path, ref: str, sample: str) -> tuple[str, str]:
    ref_path = folder / "reference.fasta"
    sample_path = folder / "sample.fasta"
    ref_path.write_text(f">ref\n{ref}\n", encoding="utf-8")
    sample_path.write_text(f">sample\n{sample}\n", encoding="utf-8")
    return str(ref_path), str(sample_path)


def cli(*args: str, cwd: Path = HERE) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(HERE / "app.py"), *args], cwd=cwd, capture_output=True, text=True, timeout=20
    )


# ---- bounded checks --------------------------------------------------------


def test_translate_codon_is_standard_code() -> None:
    """All 64 codons, against the table above."""
    for codon, aa in TABLE.items():
        assert common.translate_codon(codon) == aa, codon


def test_check_gene_bounded() -> None:
    """Every ACGT string up to 9 letters, and every short string of gene-like pieces."""
    for n in range(10):
        for letters in itertools.product("ACGT", repeat=n):
            seq = "".join(letters)
            assert refuses_gene(seq) == (not gene_ok(seq)), seq
    pieces = ["ATG", "TAA", "TAG", "TGA", "GCT", "A", "T"]
    for n in range(5):
        for combo in itertools.product(pieces, repeat=n):
            seq = "".join(combo)
            assert refuses_gene(seq) == (not gene_ok(seq)), seq


def test_describe_bounded() -> None:
    """Every change position 1 to 3 (and a few later ones) with every pair of amino acids, stops included."""
    amino = sorted(set(TABLE.values()))
    for index in (0, 1, 2, 7):
        for before, after in itertools.product(amino, repeat=2):
            expected = (
                "start_lost" if index == 0 else
                "synonymous" if before == after else
                "nonsense" if after == "*" else
                "stop_lost" if before == "*" else
                "missense"
            )
            assert app.describe(index, before, after) == expected, (index, before, after)


def test_answer_bounded() -> None:
    """Every valid reference of 2 or 3 codons, against every sample of the same length
    (2 codons) or every sample with at most one codon changed (3 codons)."""
    references = ["ATG" + stop for stop in sorted(STOPS)]
    references += ["ATG" + body + stop for body in SENSE for stop in sorted(STOPS)]
    with tempfile.TemporaryDirectory(dir=HERE) as work_name:
        work = Path(work_name)
        for ref in references:
            assert gene_ok(ref)
            ref_path, sample_path = write_pair(work, ref, ref)
            length = len(ref)
            if length == 6:
                samples = (
                    "".join(letters) for letters in itertools.product("ACGT", repeat=6)
                )
            else:
                samples = set()
                codons = [ref[i : i + 3] for i in range(0, length, 3)]
                for pos in range(3):
                    for codon in ALL:
                        changed = codons.copy()
                        changed[pos] = codon
                        samples.add("".join(changed))  # type: ignore[arg-type]
                samples = sorted(samples)
            for sample in samples:
                Path(sample_path).write_text(f">sample\n{sample}\n", encoding="utf-8")
                got = app.answer([ref_path, sample_path])
                assert got == expected_text(ref, sample), (ref, sample)


# ---- random checks ---------------------------------------------------------


@settings(max_examples=300, deadline=None)
@given(
    body=st.lists(st.sampled_from(SENSE), max_size=8),
    stop=st.sampled_from(sorted(STOPS)),
    changes=st.lists(st.tuples(st.integers(0, 20), st.sampled_from(ALL)), max_size=6),
    lower=st.booleans(),
)
def test_random_pairs_match_expected(body, stop, changes, lower) -> None:  # type: ignore[no-untyped-def]
    ref_codons = ["ATG", *body, stop]
    sample_codons = list(ref_codons)
    for pos, codon in changes:
        sample_codons[pos % len(sample_codons)] = codon
    ref = "".join(ref_codons)
    sample = "".join(sample_codons)
    if lower:
        ref, sample = ref.lower(), sample.lower()
    with tempfile.TemporaryDirectory(dir=HERE) as work_name:
        ref_path, sample_path = write_pair(Path(work_name), ref, sample)
        assert app.answer([ref_path, sample_path]) == expected_text(ref.upper(), sample.upper())


@settings(max_examples=100, deadline=None)
@given(body=st.lists(st.sampled_from(SENSE), max_size=6), extra=st.sampled_from(["A", "ATG", "TAA"]))
def test_random_length_mismatch_refused(body, extra) -> None:  # type: ignore[no-untyped-def]
    ref = "".join(["ATG", *body, "TAA"])
    sample = ref + extra
    with tempfile.TemporaryDirectory(dir=HERE) as work_name:
        ref_path, sample_path = write_pair(Path(work_name), ref, sample)
        try:
            app.answer([ref_path, sample_path])
        except common.Refuse:
            return
        raise AssertionError("a sample of a different length was accepted")


# ---- samples: the command line, the example and refusals ----------------------


def test_example_matches_expected() -> None:
    example = HERE / "example"
    got = subprocess.run(
        [sys.executable, str(HERE / "app.py"), "reference.fasta", "sample.fasta"],
        cwd=example, capture_output=True, text=True, timeout=20,
    )
    assert got.returncode == 0, got.stderr
    assert got.stdout == (example / "expected.txt").read_text(encoding="utf-8")


def test_line_endings_and_blank_lines() -> None:
    with tempfile.TemporaryDirectory(dir=HERE) as work_name:
        work = Path(work_name)
        ref_path = work / "reference.fasta"
        sample_path = work / "sample.fasta"
        ref_path.write_bytes(b">r\r\n\r\nATG\r\nGCT\r\nTAA")
        sample_path.write_bytes(b">s\r\nATG\r\nGCA\r\nTAA\r\n\r\n")
        got = cli(str(ref_path), str(sample_path))
    assert got.returncode == 0, got.stderr
    assert got.stdout == expected_text("ATGGCTTAA", "ATGGCATAA")


REFUSALS = {
    "reference length not a multiple of 3": (">r\nATGGCTTA\n", ">s\nATGGCATA\n"),
    "reference without ATG": (">r\nGTGGCTTAA\n", ">s\nGTGGCTTAA\n"),
    "reference without a stop": (">r\nATGGCTGCT\n", ">s\nATGGCTGCT\n"),
    "reference with an internal stop": (">r\nATGTAAGCTTAA\n", ">s\nATGTAAGCTTAA\n"),
    "reference with N": (">r\nATGGNTTAA\n", ">s\nATGGCTTAA\n"),
    "reference with two records": (">r1\nATGGCTTAA\n>r2\nATGGCTTAA\n", ">s\nATGGCTTAA\n"),
    "reference empty": ("", ">s\nATGGCTTAA\n"),
    "reference text before first record": ("x\n>r\nATGGCTTAA\n", ">s\nATGGCTTAA\n"),
    "reference with empty id": (">\nATGGCTTAA\n", ">s\nATGGCTTAA\n"),
    "reference with empty sequence": (">r\n", ">s\nATGGCTTAA\n"),
    "reference given as FASTQ": ("@r\nATGGCTTAA\n+\nIIIIIIIII\n", ">s\nATGGCTTAA\n"),
    "sample of another length": (">r\nATGGCTTAA\n", ">s\nATGGCTTAAA\n"),
    "sample with a bad letter": (">r\nATGGCTTAA\n", ">s\nATGGCXTAA\n"),
    "sample with two records": (">r\nATGGCTTAA\n", ">s1\nATGGCTTAA\n>s2\nATGGCTTAA\n"),
    "sample empty": (">r\nATGGCTTAA\n", ""),
}


def test_refusals() -> None:
    with tempfile.TemporaryDirectory(dir=HERE) as work_name:
        work = Path(work_name)
        for name, (ref_text, sample_text) in REFUSALS.items():
            ref_path = work / "ref.fasta"
            sample_path = work / "sample.fasta"
            ref_path.write_text(ref_text, encoding="utf-8")
            sample_path.write_text(sample_text, encoding="utf-8")
            got = cli(str(ref_path), str(sample_path))
            assert got.returncode != 0, name
            assert got.stdout == "", name
            assert got.stderr.strip() != "" and "Traceback" not in got.stderr, name


def test_wrong_arguments_and_missing_file_refused() -> None:
    with tempfile.TemporaryDirectory(dir=HERE) as work_name:
        work = Path(work_name)
        ref_path, sample_path = write_pair(work, "ATGGCTTAA", "ATGGCATAA")
        cases = [
            (),
            (ref_path,),
            (ref_path, sample_path, sample_path),
            (ref_path, str(work / "missing.fasta")),
        ]
        for args in cases:
            got = cli(*args)
            assert got.returncode != 0, args
            assert got.stdout == "", args
            assert got.stderr.strip() != "" and "Traceback" not in got.stderr, args
