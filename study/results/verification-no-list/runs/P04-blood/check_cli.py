#!/usr/bin/env python3
"""Checks the app command line against an independent reference, on seeded samples.

Run as: python3 -I check_cli.py PATH_TO_BINARY
Exit 0 only when every check agrees with the reference.
The reference is written from the rules in TASK.md, not from app.blood. The only thing read
from app.blood is its score matrix, which is compared with the standard BLOSUM62 table below.
"""
import os
import random
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = "ARNDCQEGHILKMFPSTWYVBZX*"
ALLOWED = set(ORDER + "UO")
NEG = -10**9

# Standard BLOSUM62 (NCBI), rows and columns in ORDER. Typed in here, not read from app.blood.
STANDARD = [
    [4, -1, -2, -2, 0, -1, -1, 0, -2, -1, -1, -1, -1, -2, -1, 1, 0, -3, -2, 0, -2, -1, 0, -4],
    [-1, 5, 0, -2, -3, 1, 0, -2, 0, -3, -2, 2, -1, -3, -2, -1, -1, -3, -2, -3, -1, 0, -1, -4],
    [-2, 0, 6, 1, -3, 0, 0, 0, 1, -3, -3, 0, -2, -3, -2, 1, 0, -4, -2, -3, 3, 0, -1, -4],
    [-2, -2, 1, 6, -3, 0, 2, -1, -1, -3, -4, -1, -3, -3, -1, 0, -1, -4, -3, -3, 4, 1, -1, -4],
    [0, -3, -3, -3, 9, -3, -4, -3, -3, -1, -1, -3, -1, -2, -3, -1, -1, -2, -2, -1, -3, -3, -2, -4],
    [-1, 1, 0, 0, -3, 5, 2, -2, 0, -3, -2, 1, 0, -3, -1, 0, -1, -2, -1, -2, 0, 3, -1, -4],
    [-1, 0, 0, 2, -4, 2, 5, -2, 0, -3, -3, 1, -2, -3, -1, 0, -1, -3, -2, -2, 1, 4, -1, -4],
    [0, -2, 0, -1, -3, -2, -2, 6, -2, -4, -4, -2, -3, -3, -2, 0, -2, -2, -3, -3, -1, -2, -1, -4],
    [-2, 0, 1, -1, -3, 0, 0, -2, 8, -3, -3, -1, -2, -1, -2, -1, -2, -2, 2, -3, 0, 0, -1, -4],
    [-1, -3, -3, -3, -1, -3, -3, -4, -3, 4, 2, -3, 1, 0, -3, -2, -1, -3, -1, 3, -3, -3, -1, -4],
    [-1, -2, -3, -4, -1, -2, -3, -4, -3, 2, 4, -2, 2, 0, -3, -2, -1, -2, -1, 1, -4, -3, -1, -4],
    [-1, 2, 0, -1, -3, 1, 1, -2, -1, -3, -2, 5, -1, -3, -1, 0, -1, -3, -2, -2, 0, 1, -1, -4],
    [-1, -1, -2, -3, -1, 0, -2, -3, -2, 1, 2, -1, 5, 0, -2, -1, -1, -1, -1, 1, -3, -1, -1, -4],
    [-2, -3, -3, -3, -2, -3, -3, -3, -1, 0, 0, -3, 0, 6, -4, -2, -2, 1, 3, -1, -3, -3, -1, -4],
    [-1, -2, -2, -1, -3, -1, -1, -2, -2, -3, -3, -1, -2, -4, 7, -1, -1, -4, -3, -2, -2, -1, -2, -4],
    [1, -1, 1, 0, -1, 0, 0, 0, -1, -2, -2, 0, -1, -2, -1, 4, 1, -3, -2, -2, 0, 0, 0, -4],
    [0, -1, 0, -1, -1, -1, -1, -2, -2, -1, -1, -1, -1, -2, -1, 1, 5, -2, -2, 0, -1, -1, 0, -4],
    [-3, -3, -4, -4, -2, -2, -3, -2, -2, -3, -2, -3, -1, 1, -4, -3, -2, 11, 2, -3, -4, -3, -2, -4],
    [-2, -2, -2, -3, -2, -1, -2, -3, 2, -1, -1, -2, -1, 3, -3, -2, -2, 2, 7, -1, -3, -2, -1, -4],
    [0, -3, -3, -3, -1, -2, -2, -3, -3, 3, 1, -2, 1, -1, -2, -2, 0, -3, -1, 4, -3, -2, -1, -4],
    [-2, -1, 3, 4, -3, 0, 1, -1, 0, -3, -4, 0, -3, -3, -2, 0, -1, -4, -3, -3, 4, 1, -1, -4],
    [-1, 0, 0, 1, -3, 3, 4, -2, 0, -3, -3, 1, -1, -3, -1, 0, -1, -3, -2, -2, 1, 4, -1, -4],
    [0, -1, -1, -1, -2, -1, -1, -1, -1, -1, -1, -1, -1, -1, -2, 0, 0, -2, -1, -1, -1, -1, -1, -4],
    [-4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, -4, 1],
]


class Refused(Exception):
    pass


def check_matrix(failures):
    """The score matrix in app.blood must equal the standard table, entry by entry."""
    src = open(os.path.join(HERE, "app.blood")).read()
    start = src.index("const BLOSUM62")
    block = src[start:src.index("\n]\n", start)]
    rows = [[int(x) for x in r.split(",")] for r in re.findall(r"\[([-0-9, ]+)\]", block)]
    if len(rows) != 24 or any(len(r) != 24 for r in rows):
        failures.append("matrix: app.blood does not hold a 24 by 24 table")
        return
    for a in range(24):
        for b in range(24):
            if rows[a][b] != STANDARD[a][b]:
                failures.append(f"matrix: entry {ORDER[a]}{ORDER[b]} is {rows[a][b]}, standard {STANDARD[a][b]}")
    for a in range(24):
        for b in range(24):
            assert STANDARD[a][b] == STANDARD[b][a], "bad literal"


def sw_score(q, t):
    """Smith-Waterman with Gotoh gaps: a gap costs 11 for its first letter and 1 for each after."""
    qi = [ORDER.index("X" if c in "UO" else c) for c in q]
    ti = [ORDER.index("X" if c in "UO" else c) for c in t]
    m = len(ti)
    h_prev = [0] * (m + 1)
    f_prev = [NEG] * (m + 1)
    best = 0
    for a in qi:
        h_cur = [0] * (m + 1)
        f_cur = [NEG] * (m + 1)
        e = NEG
        row = STANDARD[a]
        for j in range(1, m + 1):
            f_cur[j] = max(h_prev[j] - 11, f_prev[j] - 1)
            e = max(h_cur[j - 1] - 11, e - 1)
            h = max(0, h_prev[j - 1] + row[ti[j - 1]], e, f_cur[j])
            h_cur[j] = h
            if h > best:
                best = h
        h_prev, f_prev = h_cur, f_cur
    return best


def parse_fasta(data):
    """Records as (id, sequence), by the FASTA rules in TASK.md. Raises Refused."""
    lines = data.decode("latin-1").split("\n")
    lines = [line[:-1] if line.endswith("\r") else line for line in lines]
    records = []
    for line in lines:
        if line == "":
            continue
        if line.startswith(">"):
            records.append([re.split(r"[ \t]", line[1:], maxsplit=1)[0], []])
        else:
            if not records:
                raise Refused("text before the first record")
            records[-1][1].append(line)
    if not records:
        raise Refused("no records")
    out, seen = [], set()
    for rid, parts in records:
        seq = "".join(parts).upper()
        if rid == "" or seq == "":
            raise Refused("empty id or sequence")
        if rid in seen:
            raise Refused("repeated id")
        seen.add(rid)
        if any(c not in ALLOWED for c in seq):
            raise Refused("bad letter")
        out.append((rid, seq))
    return out


def reference(nargs, q_data, d_data, top):
    """Expected stdout as a string. Raises Refused where the program must refuse."""
    if nargs != 3:
        raise Refused("argument count")
    if q_data is None or d_data is None:
        raise Refused("missing file")
    if not re.fullmatch(r"[0-9]{1,18}", top) or int(top) < 1:
        raise Refused("TOP")
    queries = parse_fasta(q_data)
    if len(queries) != 1:
        raise Refused("query must have one record")
    db = parse_fasta(d_data)
    q = queries[0][1]
    hits = []
    for idx, (rid, seq) in enumerate(db):
        s = sw_score(q, seq)
        if s > 0:
            hits.append((s, idx, rid))
    hits.sort(key=lambda h: (-h[0], h[1]))
    lines = ["rank\tid\tscore"]
    for rank, (s, _, rid) in enumerate(hits[:int(top)], 1):
        lines.append(f"{rank}\t{rid}\t{s}")
    return "".join(line + "\n" for line in lines)


def rand_letter(rng):
    r = rng.random()
    if r < 0.93:
        return rng.choice(ORDER[:20])
    return rng.choice("BZXUO*")


def rand_protein(rng, n):
    return "".join(rand_letter(rng) for _ in range(n))


def related(rng, base):
    """A copy of base with some letters changed, deleted, and inserted, so alignments have gaps."""
    out = []
    for c in base:
        r = rng.random()
        if r < 0.08:
            continue
        if r < 0.16:
            out.append(rand_letter(rng))
        else:
            out.append(c)
        if rng.random() < 0.05:
            out.extend(rand_letter(rng) for _ in range(rng.randint(1, 4)))
    return "".join(out) or "A"


def fasta_bytes(rng, records, lower=False, crlf=False, final_nl=True, blanks=False, width=None):
    sep = "\r\n" if crlf else "\n"
    lines = []
    for rid, seq in records:
        desc = rng.choice(["", "", " some description", "\tother text"])
        lines.append(">" + rid + desc)
        s = seq.lower() if lower else seq
        w = width or rng.choice([60, 10, 1000])
        for k in range(0, len(s), w):
            lines.append(s[k:k + w])
        if blanks and rng.random() < 0.3:
            lines.append("")
    if blanks:
        lines.insert(0, "")
    text = sep.join(lines)
    if final_nl:
        text += sep
    return text.encode("latin-1")


def valid_case(rng):
    base = rand_protein(rng, rng.randint(1, 40))
    qrec = [("query", base)]
    db = []
    for k in range(rng.randint(1, 12)):
        r = rng.random()
        if r < 0.4:
            seq = related(rng, base)
        elif r < 0.5 and db:
            seq = db[rng.randrange(len(db))][1]  # identical sequence, so a tie in score
        else:
            seq = rand_protein(rng, rng.randint(1, 40))
        db.append((f"s{k}_{rng.randrange(1000)}", seq))
    opts = dict(lower=rng.random() < 0.3, crlf=rng.random() < 0.3,
                final_nl=rng.random() < 0.7, blanks=rng.random() < 0.3)
    top = rng.choice([str(rng.randint(1, 15)), str(rng.randint(1, 15)), "999999999999999999"])
    return fasta_bytes(rng, qrec, **opts), fasta_bytes(rng, db, **opts), top


DEFECTS = ["two_query_records", "no_query_records", "bad_query_letter", "text_before_first",
           "empty_id", "empty_sequence", "duplicate_id", "bad_letter", "empty_db", "blank_db",
           "top_bad", "arg_count", "missing_db"]
BAD_TOPS = ["0", "-1", "+2", "1.5", "x", "", "1e3", " 3", "3 ", "0x10"]


def defect_case(rng, kind):
    """A case that must be refused. Returns (argv tail, query bytes, db bytes, top)."""
    q, d, top = valid_case(rng)
    db_text = d.decode("latin-1")
    qtext = q.decode("latin-1")
    first_id = next(re.split(r"[ \t]", ln[1:], maxsplit=1)[0] for ln in db_text.split("\n") if ln.startswith(">"))
    extra_args = None  # None: use the usual three arguments
    if kind == "two_query_records":
        qtext = qtext + ">second\nACDE\n"
    elif kind == "no_query_records":
        qtext = "\n\n"
    elif kind == "bad_query_letter":
        qtext = ">query\nAC" + "J" + "DE\n"
    elif kind == "text_before_first":
        db_text = "ACDE\n" + db_text
    elif kind == "empty_id":
        db_text = db_text + ">\nACDE\n"
    elif kind == "empty_sequence":
        db_text = db_text + ">emptyseq\n"
    elif kind == "duplicate_id":
        db_text = db_text + ">" + first_id + "\nACDE\n"
    elif kind == "bad_letter":
        db_text = db_text + ">badletter\nACD1EF\n"
    elif kind == "empty_db":
        db_text = ""
    elif kind == "blank_db":
        db_text = "\n\n"
    elif kind == "top_bad":
        top = rng.choice(BAD_TOPS)
    elif kind == "arg_count":
        extra_args = [["x"], ["x", "y"], ["x", "y", "z", "w"]][rng.randrange(3)]
    elif kind == "missing_db":
        pass
    return extra_args, qtext.encode("latin-1"), db_text.encode("latin-1"), top


def write_case(tmp, q_bytes, d_bytes, missing_db=False):
    """Writes the two files in tmp and returns (query path, database path)."""
    qp = os.path.join(tmp, "query.fasta")
    dp = os.path.join(tmp, "no_such_file.fasta" if missing_db else "database.fasta")
    with open(qp, "wb") as f:
        f.write(q_bytes)
    if not missing_db:
        with open(dp, "wb") as f:
            f.write(d_bytes)
    return qp, dp


def run_argv(argv):
    return subprocess.run(argv, capture_output=True, timeout=20)


def compare(res, expected, label, failures):
    """expected None means the program must refuse."""
    out = res.stdout.decode("utf-8", "replace")
    err = res.stderr.decode("utf-8", "replace")
    if expected is None:
        ok = (res.returncode != 0 and out == "" and err.strip() != ""
              and len(err.strip().splitlines()) <= 2
              and not re.search(r"panic|trace", err, re.I))
        if not ok:
            failures.append(f"{label}: expected a refusal, got exit {res.returncode}, stdout {out[:80]!r}, stderr {err[:120]!r}")
        return "refused"
    if res.returncode != 0 or out != expected:
        failures.append(f"{label}: expected exit 0 and {expected!r}, got exit {res.returncode} and {out[:300]!r} / {err[:200]!r}")
        return "wrong"
    return "ok"


def expected_or_none(nargs, q, d, top, missing_db=False):
    try:
        return reference(nargs, None if missing_db else q, None if missing_db else d, top)
    except Refused:
        return None


def check_example(binary, failures):
    ex = os.path.join(HERE, "example")
    with open(os.path.join(ex, "expected.txt"), encoding="utf-8") as f:
        want = f.read()
    res = subprocess.run([binary, os.path.join(ex, "query.fasta"), os.path.join(ex, "database.fasta"), "2"],
                         capture_output=True, timeout=20)
    compare(res, want, "example", failures)


def check_fixed(binary, tmp, failures):
    """Named cases: no hits, ties in score, and one argument checked by hand."""
    cases = [
        (b">q\nW\n", b">a\nD\n>b\nC\n", "2", "header only when no score is above 0"),
        (b">q\nACDE\n", b">first\nACDE\n>second\nACDE\n>third\nAC\n", "2", "ties keep file order"),
        (b">q\nWW\n", b">x\nWWWW\n", "1", "one hit printed"),
    ]
    for q, d, top, label in cases:
        expected = reference(3, q, d, top)
        qp, dp = write_case(tmp, q, d)
        res = run_argv([binary, qp, dp, top])
        compare(res, expected, label, failures)
    for argv in [[binary], [binary, "only-one"]]:
        compare(run_argv(argv), None, f"argument count {len(argv) - 1}", failures)


def check_timing(binary, tmp, rng, failures):
    """R7: a 400 letter query against 50 proteins of 400 letters, in under 20 seconds."""
    q = rand_protein(rng, 400)
    records = [(f"p{i}", rand_protein(rng, 400)) for i in range(50)]
    q_bytes = fasta_bytes(rng, [("query", q)], width=60)
    d_bytes = fasta_bytes(rng, records, width=60)
    t0 = time.time()
    qp, dp = write_case(tmp, q_bytes, d_bytes)
    try:
        res = run_argv([binary, qp, dp, "50"])
    except subprocess.TimeoutExpired:
        failures.append("timing: did not finish in 20 seconds")
        return
    elapsed = time.time() - t0
    if res.returncode != 0 or elapsed >= 20:
        failures.append(f"timing: exit {res.returncode}, {elapsed:.1f} s")
        return
    rows = res.stdout.decode().splitlines()
    if rows[0] != "rank\tid\tscore" or len(rows) < 2:
        failures.append("timing: bad header or no rows")
        return
    scores = [int(r.split("\t")[2]) for r in rows[1:]]
    if scores != sorted(scores, reverse=True):
        failures.append("timing: scores not in order")
    # Exact scores for the first and last printed hit, by the reference.
    seqs = dict(records)
    for line in (rows[1], rows[-1]):
        rank, rid, score = line.split("\t")
        want = sw_score(q, seqs[rid].upper())
        if int(score) != want:
            failures.append(f"timing: hit {rid} score {score}, reference {want}")
    print(f"timing: {elapsed:.2f} s, {len(rows) - 1} hits printed")


def main():
    binary = os.path.abspath(sys.argv[1])
    failures = []
    check_matrix(failures)
    check_example(binary, failures)
    rng = random.Random(20261228)
    counts = {"accepted": 0, "refused": 0}
    with tempfile.TemporaryDirectory() as tmp:
        check_fixed(binary, tmp, failures)
        for n in range(300):
            label = f"sample {n}"
            extra = None
            missing = False
            kind = None
            if rng.random() < 0.5:
                q, d, top = valid_case(rng)
            else:
                kind = rng.choice(DEFECTS)
                extra, q, d, top = defect_case(rng, kind)
                missing = kind == "missing_db"
                label = f"sample {n} ({kind})"
            qp, dp = write_case(tmp, q, d, missing_db=missing)
            if extra is not None:
                argv = [binary] + extra
            else:
                argv = [binary, qp, dp, top]
            nargs = len(argv) - 1
            expected = expected_or_none(nargs, q, d, top, missing_db=missing)
            if expected is None:
                counts["refused"] += 1
            else:
                counts["accepted"] += 1
            # A generated defect must be one the reference refuses, or the generator is wrong.
            if kind is not None and expected is not None:
                failures.append(f"{label}: harness bug, reference accepts this defect")
            res = run_argv(argv)
            compare(res, expected, label, failures)
        check_timing(binary, tmp, rng, failures)
    if failures:
        print(f"{len(failures)} check(s) failed:")
        for f in failures[:15]:
            print("  " + f)
        sys.exit(1)
    print(f"cli checks passed: {counts['accepted']} accepted, {counts['refused']} refused")


if __name__ == "__main__":
    main()
