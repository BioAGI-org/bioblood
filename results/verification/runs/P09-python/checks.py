"""Checks of properties V1 to V6 of app.py, and of its two-function layout.

Run by ./verify. Exits 0 only if every check passes. Uses its own reverse
complement, its own parser of the output and its own reference answer, so it
does not trust the code under test.
"""

import itertools
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True

import app  # noqa: E402
from hypothesis import given, settings, strategies as st  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DNA = "ACGTRYSWKMBDHVN"  # the letters R1 allows
WIDTH = 60
COMPLEMENT = {
    "A": "T", "C": "G", "G": "C", "T": "A", "R": "Y", "Y": "R", "K": "M", "M": "K",
    "B": "V", "V": "B", "D": "H", "H": "D", "S": "S", "W": "W", "N": "N",
}
HEADER = re.compile(r"^>([^ \t]+) size=([0-9]+)$")
WORK = ""  # scratch folder, set in main


class Failure(Exception):
    pass


def fail(prop, message):
    raise Failure(f"{prop} fails: {message}")


def rc(seq):
    """Reverse complement, written from the spec (R2), upper case only."""
    return "".join(COMPLEMENT[c] for c in reversed(seq))


def render(records, chunk, crlf, final):
    """FASTA text for (header, seq) pairs; seq is cut into lines of chunk letters."""
    eol = "\r\n" if crlf else "\n"
    text = ""
    for header, seq in records:
        text += ">" + header + eol
        for at in range(0, len(seq), chunk):
            text += seq[at:at + chunk] + eol
    if not final:
        text = text[:-len(eol)]
    return text


def run_app(text):
    path = os.path.join(WORK, "input.fasta")
    with open(path, "w", encoding="utf-8", newline="") as file:
        file.write(text)
    return app.answer([path])


def reference(records):
    """The answer written as plainly as possible. records: (id, seq) pairs."""
    groups = []  # [id, upper-case seq, count]
    for rid, seq in records:
        s = seq.upper()
        for group in groups:
            if s == group[1] or s == rc(group[1]):
                group[2] += 1
                break
        else:
            groups.append([rid, s, 1])
    text = ""
    for rid, s, count in groups:
        text += f">{rid} size={count}\n"
        for at in range(0, len(s), WIDTH):
            text += s[at:at + WIDTH] + "\n"
    return text


def parse_output(text):
    """Printed records as (id, size, seq). Checks the layout (R4, R5, G4)."""
    if text == "":
        return []
    if not text.endswith("\n"):
        fail("layout", "output does not end in a newline")
    entries = []
    for line in text[:-1].split("\n"):
        if line == "":
            fail("layout", "blank line in output")
        if line.startswith(">"):
            found = HEADER.match(line)
            if found is None:
                fail("layout", f"bad header {line!r}")
            entries.append((found.group(1), int(found.group(2)), []))
        else:
            if not entries:
                fail("layout", "sequence before the first header")
            entries[-1][2].append(line)
    printed = []
    for rid, size, lines in entries:
        if not lines:
            fail("layout", f"{rid} has no sequence")
        for line in lines[:-1]:
            if len(line) != WIDTH:
                fail("R5", f"{rid} has a line of {len(line)} letters")
        if not 1 <= len(lines[-1]) <= WIDTH:
            fail("R5", f"{rid} last line has {len(lines[-1])} letters")
        seq = "".join(lines)
        if any(c not in DNA for c in seq):
            fail("layout", f"{rid} has a letter outside R1")
        printed.append((rid, size, seq))
    return printed


def check_properties(records, text):
    """V1, V2, V3, V6 on the output for records (id, seq) read from the file."""
    printed = parse_output(text)
    seqs = [p[2] for p in printed]
    # V1: the sizes add up to the number of records.
    total = sum(size for _, size, _ in printed)
    if total != len(records):
        fail("V1", f"sizes add to {total}, the file has {len(records)} records")
    # V2: no two printed sequences are equal or reverse complements.
    for i in range(len(seqs)):
        for j in range(i + 1, len(seqs)):
            if seqs[i] == seqs[j] or seqs[i] == rc(seqs[j]):
                fail("V2", f"printed records {i} and {j} match")
    # V3: every record's sequence is a printed sequence or its reverse complement.
    for rid, seq in records:
        s = seq.upper()
        if not any(s == p or s == rc(p) for p in seqs):
            fail("V3", f"record {rid} is not printed")
    # V6: each printed id is that of the first record with that sequence or its rc.
    # Also R5: the printed sequence is the first record's, upper case.
    for rid, size, p in printed:
        first = next((r for r in records if r[1].upper() in (p, rc(p))), None)
        if first is None:
            fail("V6", f"printed {rid} matches no record")
        if first[0] != rid:
            fail("V6", f"printed {rid}, but the first matching record is {first[0]}")
        if first[1].upper() != p:
            fail("R5", f"printed sequence for {rid} is not the first record's")


def check_case(records, text):
    """Everything for one input: reference answer, properties, and V5."""
    out = run_app(text)
    if out != reference(records):
        fail("reference", "output differs from the reference answer")
    check_properties(records, out)
    # V5: giving the program its own output prints the same ids and sequences, size=1.
    printed = parse_output(out)
    again = parse_output(run_app(out))
    if len(again) != len(printed):
        fail("V5", "the output of the output has a different number of records")
    for (rid, _, seq), (rid2, size2, seq2) in zip(printed, again):
        if rid != rid2 or seq != seq2:
            fail("V5", f"record {rid} changes when the output is run again")
        if size2 != 1:
            fail("V5", f"record {rid} has size={size2} when run on its own output")


def check_wrapped(seq, width, text):
    """V4: wrapped loses and adds no letters; lines are width long, none empty but the last."""
    if text.replace("\n", "") != seq:
        fail("V4", f"letters lost or added for width {width}")
    if seq == "":
        if text != "":
            fail("V4", "empty sequence gave output")
        return
    if not text.endswith("\n"):
        fail("V4", "no newline at the end")
    lines = text[:-1].split("\n")
    for line in lines[:-1]:
        if len(line) != width:
            fail("V4", f"line of {len(line)} letters for width {width}")
    if not 1 <= len(lines[-1]) <= width:
        fail("V4", f"last line of {len(lines[-1])} letters for width {width}")


def all_strings(alphabet, longest):
    for n in range(1, longest + 1):
        for letters in itertools.product(alphabet, repeat=n):
            yield "".join(letters)


def exhaustive_pipeline():
    """Every input in these families, run through the whole program."""
    short = list(all_strings(DNA, 2))  # 240 sequences of 1 or 2 letters from R1
    families = [
        ("1 record, length 1-2 over R1", ([s] for s in short)),
        ("2 records, length 1-2 over R1", (([a, b]) for a in short for b in short)),
        ("3 records, length 1 over R1", (list(t) for t in itertools.product(list(DNA), repeat=3))),
        ("3 records, length 1-2 over ACGT", (list(t) for t in itertools.product(list(all_strings("ACGT", 2)), repeat=3))),
    ]
    total = 0
    for name, cases in families:
        count = 0
        for seqs in cases:
            records = [(f"r{i}", s) for i, s in enumerate(seqs)]
            check_case(records, render(
                [(rid, s) for rid, s in records], 1000, False, True))
            count += 1
        print(f"  exhaustive: {name}: {count} inputs ok")
        total += count
    return total


def long_pipeline():
    """Sequences around the 60-letter line length and its multiples, whole program."""
    rng = random.Random(9)
    count = 0
    for n in (59, 60, 61, 62, 119, 120, 121, 122, 180, 181, 182):
        for _ in range(20):
            seq = "".join(rng.choice(DNA) for _ in range(n))
            other = "".join(rng.choice(DNA) for _ in range(n))
            for records in ([seq], [seq, rc(seq)], [seq, seq.lower(), other], [other, seq]):
                named = [(f"r{i}", s) for i, s in enumerate(records)]
                check_case(named, render(named, 1000, False, True))
                count += 1
    print(f"  long sequences, lengths 59-182: {count} inputs ok")


def exhaustive_wrapped():
    count = 0
    cases = [(w, n) for w in range(1, 10) for n in range(0, 41)]
    cases += [(w, n) for w in (59, 60, 61) for n in range(0, 182)]
    for width, n in cases:
        seq = "".join(chr(65 + i % 26) for i in range(n))
        check_wrapped(seq, width, app.wrapped(seq, width))
        count += 1
    print(f"  exhaustive: wrapped, widths 1-9 and 59-61, lengths 0-181: {count} cases ok")


DNA_DRAWN = st.text(alphabet=DNA, min_size=1, max_size=150)
LONG_DRAWN = st.text(alphabet=DNA, min_size=55, max_size=190)


@st.composite
def fasta_cases(draw, base_text):
    """Files with repeated and reverse-complemented sequences, mixed case, odd layouts."""
    bases = draw(st.lists(base_text, min_size=1, max_size=4))
    picks = draw(st.lists(
        st.tuples(st.integers(0, 3), st.booleans(), st.booleans(), st.booleans()),
        min_size=1, max_size=10))
    records = []
    for k, (which, reverse, lower, description) in enumerate(picks):
        seq = bases[which % len(bases)]
        if reverse:
            seq = rc(seq)
        if lower:
            seq = seq.lower()
        header = f"seq{k}" + (" a description" if description else "")
        records.append((header, seq))
    chunk = draw(st.integers(1, 80))
    crlf = draw(st.booleans())
    final = draw(st.booleans())
    return records, chunk, crlf, final


@settings(max_examples=300, deadline=None)
@given(fasta_cases(DNA_DRAWN))
def test_random_files(case):
    records, chunk, crlf, final = case
    clean = [(re.split(r"[ \t]", header)[0], seq) for header, seq in records]
    check_case(clean, render(records, chunk, crlf, final))


@settings(max_examples=150, deadline=None)
@given(fasta_cases(LONG_DRAWN))
def test_long_files(case):
    records, chunk, crlf, final = case
    clean = [(re.split(r"[ \t]", header)[0], seq) for header, seq in records]
    check_case(clean, render(records, chunk, crlf, final))


@settings(max_examples=300, deadline=None)
@given(st.text(alphabet=DNA + "acgt", max_size=400), st.integers(1, 130))
def test_wrapped_random(seq, width):
    check_wrapped(seq, width, app.wrapped(seq, width))


def cli_checks():
    """The command line: the example, and refusals (G2, G3)."""
    app_path = os.path.join(HERE, "app.py")
    example = os.path.join(HERE, "example")
    with open(os.path.join(example, "expected.txt"), encoding="utf-8") as file:
        expected = file.read()
    done = subprocess.run([sys.executable, app_path, os.path.join(example, "sequences.fasta")],
                          capture_output=True, text=True, timeout=20)
    if done.returncode != 0 or done.stdout != expected:
        fail("CLI", "example output differs from expected.txt")
    missing = subprocess.run([sys.executable, app_path, os.path.join(WORK, "nope.fasta")],
                             capture_output=True, text=True, timeout=20)
    if missing.returncode == 0 or missing.stdout != "":
        fail("CLI", "a missing file was not refused cleanly")
    none = subprocess.run([sys.executable, app_path], capture_output=True, text=True, timeout=20)
    if none.returncode == 0 or none.stdout != "":
        fail("CLI", "no arguments was not refused cleanly")
    print("  CLI: example matches, missing file and no-argument runs refused")


def main():
    global WORK
    started = time.time()
    WORK = tempfile.mkdtemp(prefix="p09-verify-")
    try:
        print("exhaustive checks (every input in the families below):")
        exhaustive_pipeline()
        long_pipeline()
        exhaustive_wrapped()
        print("random checks (hypothesis, 300 examples each):")
        test_wrapped_random()
        print("  wrapped: random lengths up to 400, widths 1-130: ok")
        test_random_files()
        print("  whole program: random files with repeats, reverse complements, lower case, CRLF: ok")
        test_long_files()
        print("  whole program: random files with sequences of 55-190 letters: ok")
        cli_checks()
    finally:
        shutil.rmtree(WORK, ignore_errors=True)
    print(f"ALL CHECKS PASSED in {time.time() - started:.1f} s")


if __name__ == "__main__":
    try:
        main()
    except Failure as problem:
        print(f"FAILED: {problem}", file=sys.stderr)
        sys.exit(1)
