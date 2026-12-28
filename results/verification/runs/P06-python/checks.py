"""Checks for properties V1-V6 of P06 (see PROPERTIES.md).

The oracle below is written from TASK.md, not copied from app.py, so a
mistake in app.py's tables or arithmetic shows up as a failed check.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from decimal import Decimal, getcontext
from itertools import product

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

import app
import common

getcontext().prec = 60

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, "app.py")
LETTERS = "ACDEFGHIKLMNPQRSTVWY"
HEADER = "id\tlength\tweight\tgravy\taromaticity\textinction"
WATER = Decimal("18.0153")
# (weight, hydropathy) per letter, copied from TASK.md.
TABLE = {
    "A": ("89.0932", "1.8"), "C": ("121.1582", "2.5"), "D": ("133.1027", "-3.5"),
    "E": ("147.1293", "-3.5"), "F": ("165.1891", "2.8"), "G": ("75.0666", "-0.4"),
    "H": ("155.1546", "-3.2"), "I": ("131.1729", "4.5"), "K": ("146.1876", "-3.9"),
    "L": ("131.1729", "3.8"), "M": ("149.2113", "1.9"), "N": ("132.1179", "-3.5"),
    "P": ("115.1305", "-1.6"), "Q": ("146.1445", "-3.5"), "R": ("174.201", "-4.5"),
    "S": ("105.0926", "-0.8"), "T": ("119.1192", "-0.7"), "V": ("117.1463", "4.2"),
    "W": ("204.2252", "-0.9"), "Y": ("181.1885", "-1.3"),
}
WORK = tempfile.mkdtemp(prefix="p06-checks-")


def exact(seq: str) -> tuple[Decimal, Decimal, Decimal, int]:
    """Weight, gravy, aromaticity and extinction of a stop-free protein, exactly."""
    n = len(seq)
    weight = sum((Decimal(TABLE[c][0]) for c in seq), Decimal(0)) - WATER * (n - 1)
    gravy = sum((Decimal(TABLE[c][1]) for c in seq), Decimal(0)) / n
    aromatic = Decimal(sum(1 for c in seq if c in "FWY")) / n
    ext = 1490 * seq.count("Y") + 5500 * seq.count("W") + 125 * (seq.count("C") // 2)
    return weight, gravy, aromatic, ext


def number(text: str, places: int) -> Decimal:
    """Checks the printed form (places decimals, or an integer if 0, no minus on zero)."""
    pattern = rf"-?\d+\.\d{{{places}}}" if places else r"\d+"
    assert re.fullmatch(pattern, text), f"bad format: {text!r}"
    value = Decimal(text)
    assert not (text.startswith("-") and value == 0), f"minus sign on zero: {text!r}"
    return value


def run(seqs: list[str]) -> list[list[str]]:
    """Runs app.answer on a FASTA file of the sequences; returns the rows as strings.

    Raises common.Refuse if the program refuses the file.
    """
    path = os.path.join(WORK, "batch.fasta")
    with open(path, "w", encoding="utf-8") as file:
        for i, seq in enumerate(seqs):
            file.write(f">r{i}\n{seq}\n")
    text = app.answer([path])
    assert text.endswith("\n") and not text.endswith("\n\n"), "output must end in one newline"
    lines = text[:-1].split("\n")
    assert lines[0] == HEADER, f"header: {lines[0]!r}"
    rows = [line.split("\t") for line in lines[1:]]
    assert len(rows) == len(seqs), "one line per record"
    for i, row in enumerate(rows):
        assert len(row) == 6, f"columns: {row!r}"
        assert row[0] == f"r{i}", f"order or id: {row[0]!r}"
    return rows


def check_exact(seqs: list[str], rows: list[list[str]]) -> None:
    """Every printed number matches the oracle (V3 range included)."""
    for seq, row in zip(seqs, rows):
        weight, gravy, aromatic, ext = exact(seq)
        assert row[1] == str(len(seq)), f"length {seq}: {row[1]}"
        got_w = number(row[2], 2)
        got_g = number(row[3], 4)
        got_a = number(row[4], 4)
        got_e = number(row[5], 0)
        assert abs(got_w - weight) <= Decimal("0.005"), f"weight {seq}: {row[2]} vs {weight}"
        assert abs(got_g - gravy) <= Decimal("0.00005"), f"gravy {seq}: {row[3]} vs {gravy}"
        assert abs(got_a - aromatic) <= Decimal("0.00005"), f"aromaticity {seq}: {row[4]} vs {aromatic}"
        assert got_e == ext, f"extinction {seq}: {row[5]} vs {ext}"
        assert Decimal("-4.5") <= got_g <= Decimal("4.5"), f"gravy out of range: {row[3]}"
        assert Decimal("0") <= got_a <= Decimal("1"), f"aromaticity out of range: {row[4]}"


def check_reverse(seqs: list[str], rows: list[list[str]]) -> None:
    """V1: reversing changes no number except possibly the last decimal."""
    back = run([seq[::-1] for seq in seqs])
    for seq, one, two in zip(seqs, rows, back):
        assert one[1] == two[1], f"length changed on reverse: {seq}"
        assert abs(number(one[2], 2) - number(two[2], 2)) <= Decimal("0.01"), f"weight on reverse: {seq}"
        assert abs(number(one[3], 4) - number(two[3], 4)) <= Decimal("0.0001"), f"gravy on reverse: {seq}"
        assert abs(number(one[4], 4) - number(two[4], 4)) <= Decimal("0.0001"), f"aromaticity on reverse: {seq}"
        assert one[5] == two[5], f"extinction on reverse: {seq}"


def check_join(seqs: list[str], rows: list[list[str]]) -> None:
    """V2: weight(A+B) is weight(A) + weight(B) - 18.0153, to within 0.02."""
    n = len(seqs)
    pairs = [(i, (i + 1) % n) for i in range(n)]
    joined = run([seqs[i] + seqs[j] for i, j in pairs])
    for (i, j), row in zip(pairs, joined):
        expected = number(rows[i][2], 2) + number(rows[j][2], 2) - WATER
        assert abs(number(row[2], 2) - expected) <= Decimal("0.02"), f"join {seqs[i]}+{seqs[j]}: {row[2]} vs {expected}"


def check_extinction(seqs: list[str], rows: list[list[str]]) -> None:
    """V4: one Y adds 1490, one W adds 5500, two Cs add 125."""
    for suffix, amount in (("Y", 1490), ("W", 5500), ("CC", 125)):
        more = run([seq + suffix for seq in seqs])
        for seq, one, two in zip(seqs, rows, more):
            diff = number(two[5], 0) - number(one[5], 0)
            assert diff == amount, f"adding {suffix} to {seq}: extinction changed by {diff}, want {amount}"


def check_star_accept(seqs: list[str], rows: list[list[str]]) -> None:
    """V5: one * at the end changes nothing."""
    starred = run([seq + "*" for seq in seqs])
    for seq, one, two in zip(seqs, rows, starred):
        assert one[1:] == two[1:], f"trailing star changed the numbers of {seq}: {one} vs {two}"


def must_refuse(seq: str) -> bool:
    """True when a sequence has a star anywhere other than as its single last letter, or is only a star."""
    stars = seq.count("*")
    return not (stars == 0 or (stars == 1 and seq.endswith("*") and len(seq) > 1))


def check_refused(seq: str) -> None:
    try:
        run([seq])
    except common.Refuse:
        return
    raise AssertionError(f"accepted but should be refused: {seq!r}")


def check_v6() -> None:
    """V6: a one-letter protein has that letter's weight and hydropathy."""
    rows = run(list(LETTERS))
    for letter, row in zip(LETTERS, rows):
        assert row[1] == "1", f"length of {letter}: {row[1]}"
        assert row[2] == f"{Decimal(TABLE[letter][0]):.2f}", f"weight of {letter}: {row[2]}"
        assert row[3] == f"{Decimal(TABLE[letter][1]):.4f}", f"hydropathy of {letter}: {row[3]}"


def props(seqs: list[str]) -> None:
    rows = run(seqs)
    check_exact(seqs, rows)
    check_reverse(seqs, rows)
    check_join(seqs, rows)
    check_extinction(seqs, rows)
    check_star_accept(seqs, rows)


EXHAUSTIVE = ["".join(p) for n in (1, 2, 3) for p in product(LETTERS, repeat=n)]
EXHAUSTIVE_STARS = [
    "".join(p) for n in (1, 2, 3) for p in product(LETTERS + "*", repeat=n)
]


def check_exhaustive() -> None:
    props(EXHAUSTIVE)


def check_exhaustive_refusals() -> None:
    for seq in EXHAUSTIVE_STARS:
        if must_refuse(seq):
            check_refused(seq)
        elif seq.endswith("*"):
            check_exact([seq[:-1]], run([seq]))


SEQ = st.text(alphabet=LETTERS, min_size=1, max_size=300)
SETTINGS = settings(max_examples=150, deadline=None, database=None,
                    suppress_health_check=list(HealthCheck))


@SETTINGS
@given(st.lists(SEQ, min_size=1, max_size=8))
def hyp_props(seqs: list[str]) -> None:
    props(seqs)


@SETTINGS
@given(st.text(alphabet=LETTERS + "*", min_size=1, max_size=40))
def hyp_stars(seq: str) -> None:
    if must_refuse(seq):
        check_refused(seq)
    else:
        stripped = seq[:-1] if seq.endswith("*") else seq
        rows = run([seq])
        check_exact([stripped], rows)


def check_cli() -> None:
    """The program run as a command: refusals exit non-zero with nothing on stdout."""
    good = os.path.join(WORK, "good.fasta")
    bad = os.path.join(WORK, "bad.fasta")
    with open(good, "w", encoding="utf-8") as file:
        file.write(">x\nACD*\n")
    with open(bad, "w", encoding="utf-8") as file:
        file.write(">x\nAC*D\n")
    ok = subprocess.run([sys.executable, "-B", APP, good], cwd=HERE, capture_output=True, text=True, timeout=20)
    assert ok.returncode == 0, ok.stderr
    assert ok.stdout.split("\n")[1].split("\t")[1:] == run(["ACD"])[0][1:], "cli output for ACD*"
    refused = subprocess.run([sys.executable, "-B", APP, bad], cwd=HERE, capture_output=True, text=True, timeout=20)
    assert refused.returncode != 0 and refused.stdout == "", "bad star must exit non-zero, silent stdout"
    assert refused.stderr.startswith("refused:") and "Traceback" not in refused.stderr, refused.stderr
    none = subprocess.run([sys.executable, "-B", APP], cwd=HERE, capture_output=True, text=True, timeout=20)
    assert none.returncode != 0 and none.stdout == "", "no arguments must be refused"


def main() -> int:
    failed = []
    try:
        steps = [
            ("exhaustive lengths 1-3, all props", check_exhaustive),
            ("exhaustive star refusals, lengths 1-3", check_exhaustive_refusals),
            ("hypothesis random proteins, all props", hyp_props),
            ("hypothesis star placements", hyp_stars),
            ("one-letter proteins", check_v6),
            ("command line refusals", check_cli),
        ]
        for name, step in steps:
            began = time.time()
            try:
                step()
                print(f"ok    {name} ({time.time() - began:.1f}s)")
            except Exception as problem:  # report every failing step
                failed.append(name)
                print(f"FAIL  {name}: {type(problem).__name__}: {problem}")
    finally:
        shutil.rmtree(WORK, ignore_errors=True)
    if failed:
        print(f"{len(failed)} check(s) failed")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
