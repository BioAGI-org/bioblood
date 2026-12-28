"""Checks for properties V1 to V6 of app.py. Run by ./verify, which exits non-zero if any check fails.

Levels used (see CLAIMS.tsv):
  V1: crosshair proof over all inputs (rules_v1.py), plus exhaustive check of the 16 pairs.
  V2-V5: exhaustive over every primer of length 8 to MAX_LENGTH over ACGT, through app.answer,
         plus hypothesis samples of mixed-case and longer primers as extra evidence.
  V5: every primer of length 0 to 8 over ACGT, and every single bad character at each place in
      a length-8 primer, through app.answer.
  V6: the two named primers, through app.answer.
"""

import itertools
import os
import subprocess
import sys
import tempfile

from hypothesis import given, settings
from hypothesis import strategies as st

import app
import common

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_LENGTH = 8
MAX_LENGTH = 9
HEADER = "name\tlength\tgc_percent\tself_complementary\ttm"
COMPLEMENT = str.maketrans("ACGT", "TGCA")
problems: list[str] = []


def expect(condition: bool, message: str) -> None:
    if not condition:
        problems.append(message)


def rc(seq: str) -> str:
    return seq.translate(COMPLEMENT)[::-1]


def run_answer(pairs: list[tuple[str, str]]) -> dict[str, tuple[str, str, str, str]]:
    """Writes a primer file, runs app.answer on it, returns name -> (length, gc, self_comp, tm)."""
    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        path = os.path.join(folder, "primers.tsv")
        with open(path, "w", encoding="utf-8") as file:
            for name, seq in pairs:
                file.write(f"{name}\t{seq}\n")
        text = app.answer([path])
    rows = text.split("\n")
    expect(rows[0] == HEADER, f"header is {rows[0]!r}")
    expect(rows[-1] == "", "output does not end in a newline")
    result = {}
    for row in rows[1:-1]:
        columns = row.split("\t")
        expect(len(columns) == 5, f"row has {len(columns)} columns: {row!r}")
        result[columns[0]] = (columns[1], columns[2], columns[3], columns[4])
    expect(set(result) == {name for name, _ in pairs}, "output names do not match input names")
    return result


def check_primers(seqs: list[str], label: str) -> None:
    """V2, V3, V4 on a list of primers (all ACGT, uppercase, length >= 8)."""
    pairs = [(f"p{i}", seq) for i, seq in enumerate(seqs)]
    rows = run_answer(pairs)
    tm_of = {}
    for i, seq in enumerate(seqs):
        length, gc, same, tm = rows[f"p{i}"]
        expect(int(length) == len(seq), f"{label} {seq}: length {length}")
        # V3: yes exactly when the primer equals its reverse complement
        expected_same = "yes" if seq == rc(seq) else "no"
        expect(same == expected_same, f"{label} {seq}: self_complementary {same}, expected {expected_same}")
        # V4: gc_percent in 0..100, 100 for only G/C, 0 for only A/T
        value = float(gc)
        expect(0.0 <= value <= 100.0, f"{label} {seq}: gc_percent {gc} out of range")
        if all(c in "GC" for c in seq):
            expect(value == 100.0, f"{label} {seq}: only G/C but gc_percent {gc}")
        if all(c in "AT" for c in seq):
            expect(value == 0.0, f"{label} {seq}: only A/T but gc_percent {gc}")
        tm_of[seq] = float(tm)
    # V2: a primer and its reverse complement have the same tm to within 0.02
    for seq in seqs:
        other = rc(seq)
        if other in tm_of:
            expect(abs(tm_of[seq] - tm_of[other]) <= 0.02, f"{label} {seq}: tm {tm_of[seq]} vs rc {tm_of[other]}")
        else:
            problems.append(f"{label} internal: reverse complement of {seq} not in the list")


def check_v1_exhaustive() -> None:
    expect(len(app.PAIRS) == len(app.ENTHALPY) == len(app.ENTROPY) == 10, "table lengths differ")
    for first, second in itertools.product("ACGT", repeat=2):
        pair = first + second
        place = app.pair_place(pair)
        expect(0 <= place < len(app.ENTHALPY), f"V1 {pair}: place {place} outside the tables")
        expect(app.pair_place(rc(pair)) == place, f"V1 {pair}: place differs from its reverse complement")


def check_v1_proof() -> None:
    """crosshair proof over all inputs; crosshair itself exits 0 even when it finds nothing."""
    command = [sys.executable, "-m", "crosshair", "check", "--analysis_kind=icontract", "--report_all",
               "--per_condition_timeout=10", "rules_v1.py"]
    done = subprocess.run(command, cwd=HERE, capture_output=True, text=True, timeout=50)
    out = done.stdout + done.stderr
    confirmed = out.count("Confirmed over all paths")
    expect(done.returncode == 0 and confirmed == 2 and "error" not in out.lower() and "Not confirmed" not in out,
           f"V1 crosshair proof did not confirm both rules:\n{out}")


def check_v5() -> None:
    """refused exactly when fewer than 8 letters or a letter outside ACGT (either case)."""
    def expected_refusal(seq: str) -> bool:
        return len(seq) < MIN_LENGTH or not set(seq.upper()) <= set("ACGT")

    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        path = os.path.join(folder, "one.tsv")

        def refused(seq: str) -> bool | str:
            with open(path, "w", encoding="utf-8") as file:
                file.write(f"x\t{seq}\n")
            try:
                app.answer([path])
            except common.Refuse:
                return True
            except Exception as problem:  # any other crash is a failure
                return f"crash {type(problem).__name__}"
            return False

        cases = []
        for length in range(0, 9):
            cases += ["".join(t) for t in itertools.product("ACGT", repeat=length)]
        base = "ACGTACGT"
        for position in range(len(base)):
            for code in range(256):
                char = chr(code)
                if char in "\n\r":
                    continue
                cases.append(base[:position] + char + base[position + 1:])
        for seq in cases:
            got = refused(seq)
            if isinstance(got, str):
                problems.append(f"V5 {seq!r}: {got}")
            elif got != expected_refusal(seq):
                problems.append(f"V5 {seq!r}: refused={got}, expected {expected_refusal(seq)}")


def check_v6() -> None:
    rows = run_answer([("a", "ACGTACGTACGT"), ("b", "ACGTAGGTACGT")])
    expect(rows["a"][3] != rows["b"][3], f"V6 tm values equal: {rows['a'][3]} and {rows['b'][3]}")


@settings(max_examples=200, deadline=None, database=None)
@given(st.lists(st.text(alphabet="ACGTacgt", min_size=8, max_size=40), min_size=1, max_size=20))
def sample_mixed(seqs: list[str]) -> None:
    """Extra evidence: random mixed-case primers of length 8 to 40."""
    upper = [s.upper() for s in seqs]
    check_primers(upper + [rc(s) for s in upper], "sample")


def main() -> int:
    check_v1_exhaustive()
    check_v1_proof()
    for length in range(MIN_LENGTH, MAX_LENGTH + 1):
        seqs = ["".join(t) for t in itertools.product("ACGT", repeat=length)]
        check_primers(seqs, f"len{length}")
    check_v5()
    check_v6()
    sample_mixed()
    if problems:
        for problem in problems[:30]:
            print("FAIL", problem, file=sys.stderr)
        print(f"{len(problems)} problem(s)", file=sys.stderr)
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
