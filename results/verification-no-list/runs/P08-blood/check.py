"""Checks for app.blood (codon usage). Run as: python3 -I check.py BINARY

The oracle below is an independent reading of TASK.md, not a copy of app.blood.
Every case runs the built binary and compares its stdout and exit code.
"""
import os
import random
import subprocess
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, ".verify-build", "work")

# NCBI table 1 (also used by 11) and table 2, codons in TCAG order (TTT, TTC, TTA, TTG, TCT, ...).
TABLES = {
    "1": "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG",
    "2": "FFLLSSSSYY**CCWWLLLLPPPPHHQQRRRRIIMMTTTTNNKKSS**VVVVAAAADDEEGGGG",
    "11": "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG",
}
TCAG = "TCAG"
OUT_BASES = "ACGT"  # output is in alphabetical order


class Refuse(Exception):
    pass


class Ambiguous(Exception):
    """Fraction lies exactly on a rounding tie; the task does not say how to round it."""


def upper_ascii(s):
    return "".join(chr(ord(c) - 32) if "a" <= c <= "z" else c for c in s)


def parse_fasta(data):
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise Refuse("not text")
    lines = text.replace("\r\n", "\n").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    records = []
    for line in lines:
        if line == "":
            continue
        if line.startswith(">"):
            rest = line[1:]
            cut = len(rest)
            for i, c in enumerate(rest):
                if c in " \t":
                    cut = i
                    break
            records.append([rest[:cut], []])
        else:
            if not records:
                raise Refuse("text before first record")
            records[-1][1].append(upper_ascii(line))
    if not records:
        raise Refuse("no records")
    seen = set()
    result = []
    for rid, parts in records:
        seq = "".join(parts)
        if rid == "" or seq == "":
            raise Refuse("empty id or sequence")
        if rid in seen:
            raise Refuse("repeated id")
        seen.add(rid)
        if any(c not in "ACGTUN" for c in seq):
            raise Refuse("bad letter")
        result.append((rid, seq))
    return result


def oracle(args):
    """The expected stdout as bytes, or raises Refuse."""
    if len(args) != 2:
        raise Refuse("argument count")
    path, table = args
    if table not in TABLES:
        raise Refuse("table")
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        raise Refuse("cannot read")
    counts = {}
    for _, seq in parse_fasta(data):
        if len(seq) % 3 != 0:
            raise Refuse("not whole codons")
        for i in range(0, len(seq), 3):
            codon = seq[i:i + 3].replace("U", "T")
            if all(c in TCAG for c in codon):
                counts[codon] = counts.get(codon, 0) + 1

    def place(codon):
        n = 0
        for c in codon:
            n = n * 4 + TCAG.index(c)
        return n

    code = TABLES[table]
    totals = {}
    for codon, n in counts.items():
        totals[code[place(codon)]] = totals.get(code[place(codon)], 0) + n
    lines = ["codon\tamino\tcount\tfraction"]
    for a in OUT_BASES:
        for b in OUT_BASES:
            for c in OUT_BASES:
                codon = a + b + c
                amino = code[place(codon)]
                n = counts.get(codon, 0)
                total = totals.get(amino, 0)
                if total == 0:
                    frac = "NA"
                else:
                    exact = Fraction(n, total) * 10000
                    if exact % 1 == Fraction(1, 2):
                        raise Ambiguous()
                    frac = "%.4f" % (n / total)
                lines.append(f"{codon}\t{amino}\t{n}\t{frac}")
    return ("\n".join(lines) + "\n").encode()


# ---------- running the binary ----------

FAILS = {}
COUNTS = {}


def bump(group, key):
    COUNTS[group] = COUNTS.get(group, 0) + 1


def fail(group, msg):
    FAILS.setdefault(group, []).append(msg)


def write(name, data):
    path = os.path.join(WORK, name)
    with open(path, "wb") as f:
        f.write(data)
    return path


def check(binary, group, label, args):
    try:
        want = oracle(args)
    except Refuse:
        want = None
    except Ambiguous:
        COUNTS[group + " ties skipped"] = COUNTS.get(group + " ties skipped", 0) + 1
        return
    try:
        p = subprocess.run([binary, *args], capture_output=True, timeout=10)
    except subprocess.TimeoutExpired:
        fail(group, f"{label}: timed out")
        return
    bump(group, "run")
    if want is None:
        ok = (p.returncode != 0 and p.stdout == b"" and p.stderr.startswith(b"refused: ")
              and p.stderr.count(b"\n") == 1)
        if not ok:
            fail(group, f"{label}: expected refusal, got exit {p.returncode}, "
                        f"stdout {p.stdout[:80]!r}, stderr {p.stderr[:120]!r}")
    else:
        ok = p.returncode == 0 and p.stdout == want and p.stderr == b""
        if not ok:
            fail(group, f"{label}: expected output, got exit {p.returncode}, "
                        f"stderr {p.stderr[:120]!r}, first diff "
                        f"{first_diff(p.stdout, want)!r}")


def first_diff(got, want):
    got_lines, want_lines = got.split(b"\n"), want.split(b"\n")
    for i, (g, w) in enumerate(zip(got_lines, want_lines)):
        if g != w:
            return (i, g[:60], w[:60])
    return (min(len(got_lines), len(want_lines)), len(got_lines), len(want_lines))


def fasta_cases(binary, group, cases):
    for n, (label, data) in enumerate(cases):
        path = write(f"{group}-{n}.fasta", data)
        for table in ("1", "2", "11"):
            check(binary, group, f"{label} table {table}", [path, table])


# ---------- random generation ----------

ALPHABET = "ACGTACGTACGTNacgtnUu"


def random_records(rng):
    recs, ids = [], set()
    for _ in range(rng.randint(1, 4)):
        while True:
            rid = "".join(rng.choice("abXY09_.|-") for _ in range(rng.randint(1, 6)))
            if rid not in ids:
                break
        ids.add(rid)
        seq = "".join(rng.choice(ALPHABET) for _ in range(3 * rng.randint(1, 25)))
        recs.append((rid, seq))
    return recs


def render(recs, rng):
    eol = rng.choice(["\n", "\r\n"])
    lines = [""] if rng.random() < 0.2 else []
    for rid, seq in recs:
        head = ">" + rid
        if rng.random() < 0.3:
            head += rng.choice([" description", "\tdesc", "  x"])
        lines.append(head)
        width = rng.randint(1, 30)
        for i in range(0, len(seq), width):
            lines.append(seq[i:i + width])
        if rng.random() < 0.2:
            lines.append("")
    text = eol.join(lines)
    if rng.random() < 0.7:
        text += eol
    return text


def mutate(text, rng):
    kind = rng.randrange(6)
    if kind == 0:  # insert a stray character anywhere
        i = rng.randrange(len(text) + 1)
        return text[:i] + rng.choice("X-*. \tN>") + text[i:]
    if kind == 1:  # delete one character
        if not text:
            return text
        i = rng.randrange(len(text))
        return text[:i] + text[i + 1:]
    if kind == 2:  # text before the first record
        return "ACG\n" + text
    if kind == 3:  # a stray non-text byte at the end (encoded as 0xff later)
        return text + "\udcff"
    if kind == 4:  # repeat the whole file, so ids repeat
        return text + text
    return text[:rng.randrange(len(text) + 1)]  # cut short


def main(binary):
    os.makedirs(WORK, exist_ok=True)
    rng = random.Random(20261228)

    # The example in the job folder.
    example = os.path.join(HERE, "example", "genes.fasta")
    with open(os.path.join(HERE, "example", "expected.txt"), "rb") as f:
        want = f.read()
    if oracle([example, "1"]) != want:
        fail("example", "oracle disagrees with example/expected.txt")
    check(binary, "example", "example genes.fasta table 1", [example, "1"])

    # Arguments.
    good = write("args.fasta", b">a\nATGAAA\n")
    for table in ("1", "2", "11"):
        check(binary, "args", f"table {table}", [good, table])
    missing = os.path.join(WORK, "no-such-file.fasta")
    bad_args = [
        [], [good], [good, "1", "x"], [good, "3"], [good, "01"], [good, ""], [good, " 1"],
        [good, "1 "], [good, "12"], [good, "-1"], [good, "0"], [good, "2.0"], [good, "I"],
        [good, "1", "extra"], [missing, "1"], [WORK, "1"],
    ]
    for args in bad_args:
        check(binary, "args", f"args {args!r}", args)

    # Hand-written FASTA cases.
    refuse_or_not = [
        ("empty file", b""),
        ("only blank lines", b"\n\n"),
        ("empty id", b">\nACG\n"),
        ("id empty after space", b"> \nACG\n"),
        ("header with no sequence", b">a\n"),
        ("first record empty", b">a\n>b\nACG\n"),
        ("text before first record", b"ACG\n>a\nACG\n"),
        ("repeated id", b">a\nACG\n>a\nACG\n"),
        ("repeated id with description", b">a\nAAA\n>a desc\nCCC\n"),
        ("ids differ in case", b">a\nACG\n>A\nACG\n"),
        ("not whole codons", b">a\nAC\n"),
        ("not whole codons in second record", b">a\nAAA\n>b\nAA\n"),
        ("bad letter", b">a\nACGX\n"),
        ("space in sequence", b">a\nAC G\n"),
        ("dash in sequence", b">a\nAC-GTA\n"),
        ("not utf-8", b">a\nACG\xff\n"),
        ("not utf-8 at end", b">a\nAAA\n\xff"),
        ("utf-8 id", b">a\xc3\xa9\nAAA\n"),
        ("tab after id", b">a\tdesc\nAAA\n"),
        ("second record ok", b">a\nAAA\n>b\nAAAAAA\n"),
        ("missing final newline", b">a\nAAA"),
        ("crlf", b">a\r\nAAA\r\nCCC\r\n"),
        ("crlf with blank line", b">a\r\n\r\nAAA\r\n"),
        ("lower case and U", b">a\nacgtnu\n"),
        ("codon split over lines", b">a\nAT\nG\n"),
        ("blank lines around", b"\n>a\n\nAAA\n\n"),
        ("sequence before header only", b"AAA\n"),
    ]
    fasta_cases(binary, "fasta", refuse_or_not)

    # Random valid files.
    for n in range(300):
        recs = random_records(rng)
        text = render(recs, rng)
        path = write(f"rand-{n}.fasta", text.encode())
        table = rng.choice(["1", "2", "11"])
        check(binary, "random", f"random file {n}", [path, table])

    # Random damaged files: the oracle decides whether each one is valid.
    for n in range(300):
        text = render(random_records(rng), rng)
        text = mutate(text, rng)
        data = text.encode("utf-8", "surrogateescape")
        if rng.random() < 0.1:
            data += b"\xff"
        path = write(f"mut-{n}.fasta", data)
        check(binary, "damaged", f"damaged file {n}", [path, rng.choice(["1", "2", "11"])])

    # Every codon, with N, U and lower case, in one file. Each table is checked on all of it.
    every = [
        ("r1", "".join(a + b + c for a in "ACGTN" for b in "ACGTN" for c in "ACGTN")),
        ("r2", "".join(a + b + c for a in "ACGU" for b in "ACGU" for c in "ACGU")),
        ("r3", "".join(a + b + c for a in "tcag" for b in "tcag" for c in "tcag")),
    ]
    data = "".join(f">{rid}\n{seq}\n" for rid, seq in every).encode()
    path = write("every-codon.fasta", data)
    for table in ("1", "2", "11"):
        check(binary, "codons", f"every codon, table {table}", [path, table])

    print("checks run per group:")
    for group in sorted(COUNTS):
        print(f"  {group}: {COUNTS[group]}")
    for group in sorted(FAILS):
        for msg in FAILS[group][:10]:
            print(f"FAIL [{group}] {msg}")
        print(f"FAIL [{group}] {len(FAILS[group])} failure(s)")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
