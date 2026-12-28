"""Matching, cutting and fragment functions in app.py, against a plain reference written here."""

import itertools
import pathlib
import tempfile

from hypothesis import assume, given, settings
from hypothesis import strategies as st

import app
import common

# Each allowed code, and the bases it stands for. Written out here, not read from app.py.
EXPAND = {
    "A": "A", "C": "C", "G": "G", "T": "T",
    "R": "AG", "Y": "CT", "S": "CG", "W": "AT", "K": "GT", "M": "AC",
    "B": "CGT", "D": "AGT", "H": "ACT", "V": "ACG", "N": "ACGT",
}
CODES = list(EXPAND)


def ref_sites(seq: str, site: str, circular: bool) -> list[int]:
    n, m = len(seq), len(site)
    if m > n:
        return []
    starts = range(n) if circular else range(n - m + 1)
    found = []
    for start in starts:
        if all(set(EXPAND[seq[(start + k) % n]]) <= set(EXPAND[site[k]]) for k in range(m)):
            found.append(start)
    return found


def ref_cuts(sites: list[int], offset: int, n: int, circular: bool) -> list[int]:
    cuts = set()
    for start in sites:
        cut = start + offset
        if circular:
            cut %= n
        elif cut == 0 or cut == n:
            continue
        cuts.add(cut)
    return sorted(cuts)


def ref_fragments(cuts: list[int], n: int, circular: bool) -> list[int]:
    if not cuts:
        return [n]
    points = cuts + [cuts[0] + n] if circular else [0] + cuts + [n]
    return sorted((points[i + 1] - points[i] for i in range(len(points) - 1)), reverse=True)


def reference(seq: str, site: str, offset: int, circular: bool) -> tuple[list[int], list[int], list[int]]:
    sites = ref_sites(seq, site, circular)
    cuts = ref_cuts(sites, offset, len(seq), circular)
    return sites, cuts, ref_fragments(cuts, len(seq), circular)


def program(seq: str, site: str, offset: int, circular: bool) -> tuple[list[int], list[int], list[int]]:
    shape = app.Shape.CIRCULAR if circular else app.Shape.LINEAR
    sites = app.find_sites(seq, site, shape)
    cuts = app.cut_places(sites, offset, len(seq), shape)
    return sites, cuts, app.fragment_lengths(cuts, len(seq), shape)


def check(seq: str, site: str, offset: int, circular: bool) -> None:
    expected = reference(seq, site, offset, circular)
    actual = program(seq, site, offset, circular)
    assert actual == expected, (seq, site, offset, circular, actual, expected)


def test_reference_matches_the_example() -> None:
    # Sanity check of the reference itself, on the folder's example.
    assert reference("AAAGAATTCCCCCGAATTCTT", "GAATTC", 1, False) == ([3, 13], [4, 14], [10, 7, 4])
    assert reference("ACGT", "GAATTC", 1, False) == ([], [], [4])


def test_every_sequence_of_up_to_two_codes_against_every_site_of_up_to_two() -> None:
    for n in (1, 2):
        for seq_letters in itertools.product(CODES, repeat=n):
            seq = "".join(seq_letters)
            for m in (1, 2):
                for site_letters in itertools.product(CODES, repeat=m):
                    site = "".join(site_letters)
                    for offset in range(m + 1):
                        for circular in (False, True):
                            check(seq, site, offset, circular)


def test_every_sequence_of_three_codes_against_every_single_code_site() -> None:
    for seq_letters in itertools.product(CODES, repeat=3):
        seq = "".join(seq_letters)
        for site in CODES:
            for offset in (0, 1):
                for circular in (False, True):
                    check(seq, site, offset, circular)


@settings(max_examples=400, deadline=None, database=None)
@given(
    st.text(alphabet=CODES, min_size=1, max_size=40),
    st.text(alphabet=CODES, min_size=1, max_size=7),
    st.integers(0, 7),
    st.booleans(),
)
def test_random_longer_inputs(seq: str, site: str, offset: int, circular: bool) -> None:
    assume(offset <= len(site))
    check(seq, site, offset, circular)


@settings(max_examples=200, deadline=None, database=None)
@given(st.text(alphabet=CODES, min_size=1, max_size=3), st.booleans())
def test_long_sites_never_match_a_short_sequence(seq: str, circular: bool) -> None:
    site = "N" * (len(seq) + 1)
    assert app.find_sites(seq, site, app.Shape.CIRCULAR if circular else app.Shape.LINEAR) == []


HERE = pathlib.Path(__file__).resolve().parent


def accepted(args: list[str]) -> bool:
    try:
        app.answer(args)
    except common.Refuse:
        return False
    return True


def test_every_printable_character_as_a_site_letter_and_as_a_sequence_letter() -> None:
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".check-") as directory:
        path = pathlib.Path(directory) / "one.fasta"
        for char in (chr(code) for code in range(0x21, 0x7F)):
            should_pass = char.upper() in CODES
            path.write_text(f">r\nACGT{char}\n", encoding="utf-8")
            assert accepted([str(path), "G", "0", "linear"]) is should_pass, ("sequence letter", char)
            assert accepted([str(path), "G" + char, "0", "linear"]) is should_pass, ("site letter", char)
