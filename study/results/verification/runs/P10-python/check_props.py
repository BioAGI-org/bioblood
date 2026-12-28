"""Checks properties V1 to V6 of P10 (PROPERTIES.md). Run by ./verify.

Every check is exhaustive over the bound stated in CLAIMS.tsv. A fixed-seed random run
adds longer inputs on top; it does not change the claim level.
"""

import itertools
import random
import sys
import time

import app
from app import Shape

# Each letter and the bases it can stand for, written from TASK.md R1. Not copied from app.py.
STANDS = {
    "A": "A", "C": "C", "G": "G", "T": "T",
    "R": "AG", "Y": "CT", "S": "CG", "W": "AT", "K": "GT", "M": "AC",
    "B": "CGT", "D": "AGT", "H": "ACT", "V": "ACG", "N": "ACGT",
}
ALL_LETTERS = list(STANDS)
SEQ_LETTERS = "ACGTN"
SEQ_BOUND = 4    # sequences of up to this many letters (SEQ_LETTERS) for the full pipeline
SITE_BOUND = 2   # sites of up to this many letters (all 15 codes)
LETTER_BOUND = 2 # for the letter-level V4 check: sequence and site of up to this many codes
RANDOM_CASES = 3000
RANDOM_SEED = 20261228

Failure = tuple[str, str]


def reference_sites(seq: str, site: str, shape: Shape) -> list[int]:
    """Start places where the site matches, by TASK.md R2 and R3."""
    size, width = len(seq), len(site)
    if width > size:
        return []
    starts = range(size) if shape == Shape.CIRCULAR else range(size - width + 1)
    found = []
    for start in starts:
        if all(set(STANDS[seq[(start + k) % size]]) <= set(STANDS[site[k]]) for k in range(width)):
            found.append(start)
    return found


def pipeline(seq: str, site: str, offset: int, shape: Shape) -> tuple[list[int], list[int], list[int]]:
    """The same three steps as answer() in app.py."""
    size = len(seq)
    sites = app.find_sites(seq, site, shape)
    cuts = app.cut_places(sites, offset, size, shape)
    return sites, cuts, app.fragment_lengths(cuts, size, shape)


def shape_failures(size: int, shape: Shape, cuts: list[int], fragments: list[int]) -> list[Failure]:
    found: list[Failure] = []
    low = 1 if shape == Shape.LINEAR else 0
    if any(not low <= cut <= size - 1 for cut in cuts):
        found.append(("V3", f"cut outside {low}..{size - 1}: {cuts}"))
    if any(a >= b for a, b in zip(cuts, cuts[1:])):
        found.append(("V3", f"cuts not rising, or repeated: {cuts}"))
    if sum(fragments) != size or any(length <= 0 for length in fragments):
        found.append(("V1", f"fragments {fragments} for length {size}"))
    if shape == Shape.LINEAR:
        expected = len(cuts) + 1
    else:
        expected = max(1, len(cuts))
    if len(fragments) != expected:
        found.append(("V2", f"{len(fragments)} fragments for {len(cuts)} cuts, {shape.name}"))
    return found


def case_failures(seq: str, site: str, offset: int, shape: Shape) -> list[Failure]:
    sites, cuts, fragments = pipeline(seq, site, offset, shape)
    found = shape_failures(len(seq), shape, cuts, fragments)
    expected = reference_sites(seq, site, shape)
    if sites != expected:
        found.append(("V4", f"{seq} {site} {shape.name}: got {sites}, expected {expected}"))
    return found


def cross_failures(seq: str, site: str, offset: int) -> list[Failure]:
    """V5 (rotation of a circular sequence) and V6 (circular never fewer sites than linear)."""
    found: list[Failure] = []
    circular_sites, _, circular_frags = pipeline(seq, site, offset, Shape.CIRCULAR)
    linear_sites = app.find_sites(seq, site, Shape.LINEAR)
    if len(circular_sites) < len(linear_sites):
        found.append(("V6", f"{seq} {site}: circular {len(circular_sites)} < linear {len(linear_sites)}"))
    for r in range(1, len(seq)):
        rotated = seq[r:] + seq[:r]
        rot_sites, _, rot_frags = pipeline(rotated, site, offset, Shape.CIRCULAR)
        if len(rot_sites) != len(circular_sites) or sorted(rot_frags) != sorted(circular_frags):
            found.append(("V5", f"{seq} {site} offset {offset} rotated by {r}: "
                                f"{len(circular_sites)} sites {circular_frags} vs "
                                f"{len(rot_sites)} sites {rot_frags}"))
    return found


def seqs_up_to(letters: str, longest: int):
    for n in range(1, longest + 1):
        for chars in itertools.product(letters, repeat=n):
            yield "".join(chars)


def sites_up_to(longest: int):
    for n in range(1, longest + 1):
        for chars in itertools.product(ALL_LETTERS, repeat=n):
            yield "".join(chars)


def guarded(found: list[Failure], check, *args) -> None:
    try:
        found.extend(check(*args))
    except Exception as problem:  # a crash on valid input is a failure
        found.append(("crash", f"{args}: {type(problem).__name__}: {problem}"))


def main() -> int:
    started = time.time()
    found: list[Failure] = []
    cases = 0

    # Part 1: the cut and fragment steps on every set of starts, sizes up to 7 (V1, V2, V3).
    for size in range(1, 8):
        for shape in (Shape.LINEAR, Shape.CIRCULAR):
            for width in range(1, size + 1):
                pool = range(size - width + 1) if shape == Shape.LINEAR else range(size)
                for count in range(len(pool) + 1):
                    for chosen in itertools.combinations(pool, count):
                        for offset in range(width + 1):
                            cases += 1
                            cuts = app.cut_places(list(chosen), offset, size, shape)
                            fragments = app.fragment_lengths(cuts, size, shape)
                            found.extend(shape_failures(size, shape, cuts, fragments))

    # Part 2: find_sites on all codes, and the whole pipeline on short sequences (V1 to V4).
    for seq in seqs_up_to("ACGTN", SEQ_BOUND):
        for site in sites_up_to(SITE_BOUND):
            for offset in range(len(site) + 1):
                for shape in (Shape.LINEAR, Shape.CIRCULAR):
                    cases += 1
                    guarded(found, case_failures, seq, site, offset, shape)
                if len(seq) <= SEQ_BOUND:
                    cases += 1
                    guarded(found, cross_failures, seq, site, offset)

    # Part 3: find_sites against the spec for every pair of codes up to LETTER_BOUND (V4).
    for seq in sites_up_to(LETTER_BOUND):
        for site in sites_up_to(LETTER_BOUND):
            for shape in (Shape.LINEAR, Shape.CIRCULAR):
                cases += 1
                if app.find_sites(seq, site, shape) != reference_sites(seq, site, shape):
                    found.append(("V4", f"{seq} {site} {shape.name}"))

    # Part 4: fixed-seed random longer inputs, all codes (V1 to V6).
    rng = random.Random(RANDOM_SEED)
    for _ in range(RANDOM_CASES):
        seq = "".join(rng.choice(ALL_LETTERS) for _ in range(rng.randint(5, 30)))
        site = "".join(rng.choice(ALL_LETTERS) for _ in range(rng.randint(1, 6)))
        offset = rng.randint(0, len(site))
        shape = rng.choice((Shape.LINEAR, Shape.CIRCULAR))
        cases += 1
        guarded(found, case_failures, seq, site, offset, shape)
        if shape == Shape.CIRCULAR:
            guarded(found, cross_failures, seq, site, offset)

    elapsed = time.time() - started
    if found:
        by_property: dict[str, list[str]] = {}
        for prop, text in found:
            by_property.setdefault(prop, []).append(text)
        for prop in sorted(by_property):
            print(f"{prop} FAILED ({len(by_property[prop])} cases), first: {by_property[prop][0]}")
        print(f"{cases} cases, {elapsed:.1f} s")
        return 1
    print(f"V1 to V6 hold on all {cases} cases ({elapsed:.1f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
