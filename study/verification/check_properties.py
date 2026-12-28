"""Check on random input that every property is true of the correct Python programs."""
import importlib
import pathlib
import random
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "planted/python"))
import common

rng = random.Random(3)
P = {f"P{n:02}": importlib.import_module(f"P{n:02}") for n in range(1, 11)}
folder = pathlib.Path(tempfile.mkdtemp())
rc = common.reverse_complement


def pick(letters, low, high):
    return "".join(rng.choices(letters, k=rng.randint(low, high)))


def go(task, *args):
    """Run a program. Arguments with a line break are files. Returns rows without the header, or None for a refusal."""
    given = []
    for i, a in enumerate(args):
        if "\n" in a:
            (folder / str(i)).write_text(a)
            a = str(folder / str(i))
        given.append(a)
    try:
        return [line.split("\t") for line in P[task].answer(given).splitlines()][1:]
    except common.Refuse:
        return None


def fa(*seqs):
    return "".join(f">s{i}\n{s}\n" for i, s in enumerate(seqs))


def near(a, b, by):
    return abs(float(a) - float(b)) <= by + 1e-9


for _ in range(400):
    # P01
    reads = [(s, "".join(chr(33 + rng.randint(0, 9)) for _ in s)) for s in (pick("ACGTN", 1, 12) for _ in range(5))]
    text = "".join(f"@r\n{s}\n+\n{q}\n" for s, q in reads)
    quality, limit = [rng.randint(0, 5) for _ in range(rng.randint(0, 7))], rng.randint(0, 5)
    end = P["P01"].trimmed_length(quality, limit)
    assert end <= len(quality) and (end == 0 or quality[end - 1] >= limit) and all(q < limit for q in quality[end:])
    out = lambda q, n: [r[1] for r in [["", str(len(reads))], *go("P01", text, str(q), str(n))]]
    base = out(0, 1)
    assert base[0] == base[1] and base[2] == base[3]
    q, n = rng.randint(0, 9), rng.randint(1, 9)
    for more in (out(q + 1, n), out(q, n + 1)):
        assert int(more[1]) <= int(out(q, n)[1]) and int(more[3]) <= int(out(q, n)[3])
    assert out(q, n)[5] == "NA" or 0 <= float(out(q, n)[5]) <= 100
    # P02
    s = pick("ACGTACGTACGTN" if rng.random() < 0.3 else "ATG", 1, 90)
    rows, back = go("P02", fa(s), "1"), go("P02", fa(rc(s)), "1")
    for _, strand, a, b, size, protein in rows:
        a, b, size = int(a), int(b), int(size)
        assert protein[0] == "M" and "*" not in protein and b - a + 1 == 3 * (size + 1) and size == len(protein)
        t, start = (s, a - 1) if strand == "+" else (rc(s), len(s) - b)
        orf = t[start : start + b - a + 1]
        assert orf[:3] == "ATG" and "".join(common.translate_codon(orf[i : i + 3]) for i in range(0, len(orf), 3)) == protein + "*"
        at = start - 3
        while at >= 0 and common.translate_codon(t[at : at + 3]) != "*":
            assert t[at : at + 3] != "ATG"
            at -= 3
    flip = {(("-" if x[1] == "+" else "+"), len(s) - int(x[3]) + 1, len(s) - int(x[2]) + 1, x[5]) for x in back}
    assert {(x[1], int(x[2]), int(x[3]), x[5]) for x in rows} == flip
    assert rows == sorted(rows, key=lambda x: (int(x[2]), int(x[3]), x[1]))
    # P03
    s = pick("ACGT", 1, 20)
    row = go("P03", f"a\t{s}\n")
    assert (row is None) == (len(s) < 8)
    if row:
        assert near(row[0][4], go("P03", f"a\t{rc(s)}\n")[0][4], 0.02) and (row[0][3] == "yes") == (s == rc(s))
        assert 0 <= float(row[0][2]) <= 100
    # P04
    score = lambda a, b: P["P04"].best_score(P["P04"].encode(a), P["P04"].encode(b))
    a, b, c = (pick("ARNDCQEGHILKMFPSTWYV", 1, 12) for _ in range(3))
    M, L = P["P04"].BLOSUM62, P["P04"].LETTERS
    assert score(a, b) == score(b, a) >= 0 and score(a, b + c) >= score(a, b)
    assert score(a, a) == sum(M[L.index(x)][L.index(x)] for x in a)
    # P05
    ref = "ATG" + "".join(rng.choice(["GCT", "TGG", "AAA", "CGA"]) for _ in range(5)) + "TAA"
    sample = "".join(rng.choice("ACGT") if rng.random() < 0.1 else x for x in ref)
    rows = go("P05", fa(ref), fa(sample))
    made = [ref[i : i + 3] for i in range(0, len(ref), 3)]
    assert len(rows) == sum(ref[i : i + 3] != sample[i : i + 3] for i in range(0, len(ref), 3))
    for row in rows:
        made[int(row[0]) - 1] = row[2]
    assert "".join(made) == sample and go("P05", fa(ref), fa(ref)) == [] and go("P05", fa(ref), fa(ref + "A")) is None
    # P06
    a, b = pick("ACDEFGHIKLMNPQRSTVWY", 1, 30), pick("ACDEFGHIKLMNPQRSTVWY", 1, 30)
    x, y, z, r, star = (go("P06", fa(s))[0] for s in (a, b, a + b, a[::-1], a + "*"))
    assert near(z[2], float(x[2]) + float(y[2]) - 18.0153, 0.02) and x == star and go("P06", fa(a + "*" + b)) is None
    assert near(x[2], r[2], 0.01) and near(x[3], r[3], 0.0001) and x[4:] == r[4:]
    assert -4.5 <= float(x[3]) <= 4.5 and 0 <= float(x[4]) <= 1
    for extra, light in (("Y", 1490), ("W", 5500), ("CC", 125)):
        assert int(go("P06", fa(a + extra))[0][5]) - int(x[5]) == light
    # P07
    codes = list({pick("ACGT", 3, 3) for _ in range(4)})
    names = "".join(f"n{i}\t{c}\n" for i, c in enumerate(codes))
    out = lambda k, n=names: go("P07", n, text, str(k))
    for k in (0, 1, 2):
        rows = out(k)
        given = sum(int(r[1]) for r in rows[:-2])
        assert sum(int(r[1]) for r in rows) == len(reads)
        assert sum(int(r[2]) for r in rows) + 3 * given == sum(len(s) for s, _ in reads)
        assert int(out(k + 1)[-1][1]) <= int(rows[-1][1])
        turned = "".join(reversed(names.splitlines(True)))
        assert sorted(out(k, turned)) == sorted(rows)
    assert [int(r[1]) for r in out(0)[:-2]] == [sum(s.startswith(c) for s, _ in reads) for c in codes]
    # P08
    genes = [pick("ACGTN", 1, 1) * 0 + "".join(pick("ACGTACGTN", 3, 3) for _ in range(6)) for _ in range(3)]
    rows = go("P08", fa(*genes), "2")
    codons = [g[i : i + 3] for g in genes for i in range(0, 18, 3)]
    assert sum(int(r[2]) for r in rows) == sum("N" not in c for c in codons)
    assert [r[0] for r in rows] == sorted(a + b + c for a in "ACGT" for b in "ACGT" for c in "ACGT")
    for amino in {r[1] for r in rows}:
        mine = [r for r in rows if r[1] == amino]
        assert all(r[3] == "NA" for r in mine) if sum(int(r[2]) for r in mine) == 0 else near(sum(float(r[3]) for r in mine), 1, 0.001)
    assert rows == go("P08", fa(*genes[::-1]), "2") == go("P08", fa(genes[0][:6], genes[0][6:], *genes[1:]), "2")
    # P09
    seqs = [pick("ACN", 1, 3) if rng.random() < 0.5 else pick("ACGT", 1, 3) for _ in range(8)]
    (folder / "f").write_text(fa(*seqs))
    text9 = P["P09"].answer([str(folder / "f")])
    lines = text9.splitlines()
    printed = lines[1::2]
    assert sum(int(x.split("=")[1]) for x in lines[::2]) == 8 and all(s in printed or rc(s) in printed for s in seqs)
    assert not any(a in (b, rc(b)) for i, a in enumerate(printed) for b in printed[:i])
    for x, s in zip(lines[::2], printed):
        assert x.split()[0] == f">s{min(i for i, t in enumerate(seqs) if t in (s, rc(s)))}"
    (folder / "f").write_text(text9)
    again = P["P09"].answer([str(folder / "f")]).splitlines()
    assert again[1::2] == printed and all(x.endswith("size=1") for x in again[::2])
    # P10
    s, site = pick("ACGTACGTRN", 1, 14), pick("ACGTRYN", 1, 4)
    offset = str(rng.randint(0, len(site)))
    one = {shape: go("P10", fa(s), site, offset, shape)[0] for shape in ("linear", "circular")}
    for shape, (_, sites, cuts, fragments) in one.items():
        cuts = [] if cuts == "-" else [int(c) for c in cuts.split(",")]
        fragments = [int(f) for f in fragments.split(",")]
        assert sum(fragments) == len(s) and min(fragments) > 0 and cuts == sorted(set(cuts))
        assert len(fragments) == (len(cuts) + 1 if shape == "linear" else max(1, len(cuts)))
        assert all((1 if shape == "linear" else 0) <= c < len(s) for c in cuts)
    k = rng.randint(0, len(s))
    turned = go("P10", fa(s[k:] + s[:k]), site, offset, "circular")[0]
    assert turned[1] == one["circular"][1] and turned[3] == one["circular"][3]
    assert int(one["circular"][1]) >= int(one["linear"][1])
tables = [[r[1] for r in go("P08", ">a\nATG\n", n)] for n in ("1", "11", "2")]
order = [r[0] for r in go("P08", ">a\nATG\n", "1")]
assert tables[0] == tables[1] and {c for c, a, b in zip(order, tables[0], tables[2]) if a != b} == {"AGA", "AGG", "ATA", "TGA"}
a, b = (go("P03", f"a\t{s}\n")[0][4] for s in ("ACGTACGTACGT", "ACGTAGGTACGT"))
assert a != b
print("every property held on 400 random rounds")
