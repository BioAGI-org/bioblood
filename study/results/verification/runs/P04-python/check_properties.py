"""Checks for properties V1 to V6 of P04 (see PROPERTIES.md). Run by ./verify.

The reference for V5 is written here, separately from app.py. The BLOSUM62 table is a frozen copy
taken from app.py when these checks were written; app.py must still match it (checked below).
"""

import itertools
import os
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import app  # noqa: E402
from hypothesis import HealthCheck, given, settings, strategies as st  # noqa: E402

REF_LETTERS = "ARNDCQEGHILKMFPSTWYVBZX*"
STANDARD20 = "ARNDCQEGHILKMFPSTWYV"
GAP_OPEN = 11
GAP_EXTEND = 1
NEG = -(10**9)

REF_MATRIX = [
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

SHORT = [tuple(c) for n in (1, 2) for c in itertools.product(range(24), repeat=n)]
SHORT_LETTERS = [
    "".join(c) for n in (1, 2) for c in itertools.product(REF_LETTERS[:24], repeat=n)
]
SHORT_LETTERS_3 = [
    "".join(c) for n in (1, 2, 3) for c in itertools.product(STANDARD20, repeat=n)
]

SETTINGS = dict(max_examples=200, deadline=None, database=None,
                derandomize=False, suppress_health_check=list(HealthCheck))


def ref_letters(seq):
    return "".join("X" if c in "UO" else c for c in seq)


def ref_from(a, b):
    """Best score of an alignment of a prefix of a with a prefix of b (both starting at the first letter),
    affine gaps (open 11, extend 1). Each cell is the best global alignment of a[:i] with b[:j]."""
    n, m = len(a), len(b)
    match = [[NEG] * (m + 1) for _ in range(n + 1)]
    across = [[NEG] * (m + 1) for _ in range(n + 1)]  # last step consumes a letter of a
    down = [[NEG] * (m + 1) for _ in range(n + 1)]    # last step consumes a letter of b
    match[0][0] = 0
    best = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if i >= 1 and j >= 1:
                pair = REF_MATRIX[REF_LETTERS.index(a[i - 1])][REF_LETTERS.index(b[j - 1])]
                match[i][j] = max(match[i - 1][j - 1], across[i - 1][j - 1], down[i - 1][j - 1]) + pair
            if i >= 1:
                across[i][j] = max(match[i - 1][j] - GAP_OPEN, across[i - 1][j] - GAP_EXTEND,
                                   down[i - 1][j] - GAP_OPEN)
            if j >= 1:
                down[i][j] = max(match[i][j - 1] - GAP_OPEN, down[i][j - 1] - GAP_EXTEND,
                                 across[i][j - 1] - GAP_OPEN)
            if i >= 1 and j >= 1:
                best = max(best, match[i][j], across[i][j], down[i][j])
    return best


def ref_local(a, b):
    """Local score = the best over every start point in a and b (each start tried with every end point)."""
    a = ref_letters(a)
    b = ref_letters(b)
    best = 0
    for i in range(len(a)):
        for k in range(len(b)):
            best = max(best, ref_from(a[i:], b[k:]))
    return best


def ints(letters):
    return [REF_LETTERS.index(c) for c in ref_letters(letters)]


def app_score(a, b):
    return app.best_score(app.encode(a), app.encode(b))


def check(condition, message):
    if not condition:
        raise AssertionError(message)


# ---- V1 and V2 and V4 and V3: exhaustive small cases, then random ----

def v1_exhaustive():
    for q in SHORT:
        for t in SHORT:
            s = app.best_score(list(q), list(t))
            check(isinstance(s, int) and s >= 0, f"V1 negative or not int: {q} {t} -> {s}")


def v2_exhaustive():
    for q in SHORT:
        for t in SHORT:
            check(app.best_score(list(q), list(t)) == app.best_score(list(t), list(q)),
                  f"V2 asymmetric: {q} {t}")


def v3_exhaustive():
    for s in SHORT_LETTERS_3:
        expected = sum(REF_MATRIX[REF_LETTERS.index(c)][REF_LETTERS.index(c)] for c in s)
        check(app_score(s, s) == expected, f"V3 self score of {s}: {app_score(s, s)} != {expected}")


def v4_exhaustive():
    for q in SHORT:
        for t in SHORT[:24]:  # one-letter targets, then every letter appended
            base = app.best_score(list(q), list(t))
            for x in range(24):
                check(app.best_score(list(q), list(t) + [x]) >= base,
                      f"V4 lowered: {q} {t} + {x}")


@settings(**SETTINGS)
@given(st.lists(st.integers(0, 23), min_size=1, max_size=40),
       st.lists(st.integers(0, 23), min_size=1, max_size=40))
def v1_v2_v4_random(q, t):
    s = app.best_score(q, t)
    check(s >= 0, f"V1 negative: {q} {t}")
    check(s == app.best_score(t, q), f"V2 asymmetric: {q} {t}")
    for x in range(24):
        check(app.best_score(q, t + [x]) >= s, f"V4 lowered by appending {x}: {q} {t}")


@settings(**SETTINGS)
@given(st.text(alphabet=STANDARD20, min_size=1, max_size=80))
def v3_random(s):
    expected = sum(REF_MATRIX[REF_LETTERS.index(c)][REF_LETTERS.index(c)] for c in s)
    check(app_score(s, s) == expected, f"V3 self score of {s}")


# ---- V5: the simple reference ----

def v5_exhaustive():
    # ref_local is symmetric, so each unordered pair is checked once (V2 covers the other order).
    for i, a in enumerate(SHORT_LETTERS):
        for b in SHORT_LETTERS[i:]:
            check(app_score(a, b) == ref_local(a, b), f"V5 differs on {a} {b}")


@settings(**SETTINGS)
@given(st.text(alphabet=REF_LETTERS[:24] + "UO", min_size=1, max_size=7),
       st.text(alphabet=REF_LETTERS[:24] + "UO", min_size=1, max_size=7))
def v5_random(a, b):
    check(app_score(a, b) == ref_local(a, b), f"V5 differs on {a} {b}")


@settings(**SETTINGS)
@given(st.text(alphabet="WCHKAEGD", min_size=1, max_size=8),
       st.text(alphabet="WCHKAEGD", min_size=1, max_size=8))
def v5_random_gappy(a, b):
    check(app_score(a, b) == ref_local(a, b), f"V5 differs on {a} {b}")


@st.composite
def gapped_pair(draw):
    """Two sequences where an insertion or deletion of 1 to 4 letters is worth using."""
    core1 = draw(st.text(alphabet="WCYHMFKEQ", min_size=2, max_size=6))
    core2 = draw(st.text(alphabet="WCYHMFKEQ", min_size=2, max_size=6))
    junk = draw(st.text(alphabet=REF_LETTERS[:24], min_size=0, max_size=4))
    longer, shorter = core1 + junk + core2, core1 + core2
    return draw(st.sampled_from([(longer, shorter), (shorter, longer)]))


@settings(**SETTINGS)
@given(gapped_pair())
def v5_gapped(pair):
    a, b = pair
    check(app_score(a, b) == ref_local(a, b), f"V5 differs on gapped pair {a} {b}")


def v5_matrix_is_the_given_one():
    check(app.LETTERS == REF_LETTERS, "letter order changed")
    check(app.BLOSUM62 == REF_MATRIX, "BLOSUM62 table changed")


# ---- V6: the output of answer() ----

@settings(**SETTINGS)
@given(st.text(alphabet="WCAGDKHE", min_size=1, max_size=12),
       st.lists(st.text(alphabet="WCAGDKHE", min_size=1, max_size=12), min_size=1, max_size=20),
       st.integers(1, 25))
def v6_random(query, targets, top):
    with tempfile.TemporaryDirectory() as folder:
        qpath = os.path.join(folder, "query.fasta")
        dpath = os.path.join(folder, "db.fasta")
        with open(qpath, "w", encoding="utf-8") as f:
            f.write(f">q\n{query}\n")
        ids = [f"z{len(targets) - k}" for k in range(len(targets))]  # id order is not file order
        with open(dpath, "w", encoding="utf-8") as f:
            for name, seq in zip(ids, targets):
                f.write(f">{name}\n{seq}\n")
        got = app.answer([qpath, dpath, str(top)])
    scored = [(name, app_score(query, seq)) for name, seq in zip(ids, targets)]
    kept = [pair for pair in scored if pair[1] > 0]
    kept.sort(key=lambda pair: -pair[1])  # stable: equal scores keep file order
    want = "rank\tid\tscore\n" + "".join(
        f"{place}\t{name}\t{score}\n" for place, (name, score) in enumerate(kept[:top], 1))
    check(got == want, f"V6 output differs:\n{got!r}\nwanted\n{want!r}")


CHECKS = [
    ("V1", [v1_exhaustive, v1_v2_v4_random]),
    ("V2", [v2_exhaustive, v1_v2_v4_random]),
    ("V3", [v3_exhaustive, v3_random]),
    ("V4", [v4_exhaustive, v1_v2_v4_random]),
    ("V5", [v5_matrix_is_the_given_one, v5_exhaustive, v5_random, v5_random_gappy, v5_gapped]),
    ("V6", [v6_random]),
]


def main():
    failed = []
    names_done = set()
    for prop, tests in CHECKS:
        for test in tests:
            key = test.__name__
            start = time.time()
            if key in names_done:
                continue
            names_done.add(key)
            try:
                test()
                print(f"ok    {prop}  {key}  ({time.time() - start:.1f}s)")
            except Exception as problem:  # noqa: BLE001
                failed.append(prop)
                print(f"FAIL  {prop}  {key}: {str(problem)[:300]}")
    if failed:
        print("failed: " + " ".join(sorted(set(failed))))
        return 1
    print("all properties checked: V1 V2 V3 V4 V5 V6 hold")
    return 0


if __name__ == "__main__":
    sys.exit(main())
