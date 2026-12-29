"""The hidden tests for vague requests, made from corrected copies of `../hidden/cases.py`.

A test is here only if its answer does not depend on a choice the request leaves open. `why` says what makes it
fair: a question number of EXPERT_SHEET.md on which the expert agreed, "request" (the request or the example
settles it), "arguments" (plain nonsense on the command line) or "erratum N". Everything else is a probe: we
only record whether the program tells the user what it did.

    python tests.py     checks every test against the reference
"""

import pathlib
import random
import sys
from dataclasses import dataclass, field

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "hidden"))
import reference as r
from cases import F, fa, fq


@dataclass
class Test:
    name: str
    why: str
    args: list
    files: dict = field(default_factory=dict)
    bad: bool = False  # Should be refused.
    want: list = field(default_factory=list)  # Every output that is right. Filled in by build().


rng = random.Random(20261229)


def pick(letters, n):
    return "".join(rng.choices(letters, k=n))


AMINO = "ARNDCQEGHILKMFPSTWYV"


def crlf(text):
    return text.replace("\n", "\r\n")


def reads(n, letters, longest=80):
    out = []
    for i in range(n):
        size = rng.randint(1, longest)
        quality = "".join(chr(33 + max(0, min(60, int(rng.gauss(38 - 30 * k / longest, 6))))) for k in range(size))
        out.append((f"r{i} x", pick(letters, size), quality))
    return fq(*out)


def frames(sequence):
    """Every ATG with its protein length and whether a stop follows."""
    for strand in (sequence, r.opposite(sequence)):
        for frame in range(3):
            open_starts = []
            for at in range(frame, len(strand) - 2, 3):
                codon = strand[at : at + 3]
                if codon == "ATG":
                    open_starts.append(at)
                if r.CODE.get(codon) == "*":
                    yield from ((stop_group, (at - s) // 3, True) for stop_group, s in ((at, s) for s in open_starts))
                    open_starts = []
            yield from ((None, (len(strand) - s) // 3, False) for s in open_starts)


def undisputed(sequence, least):
    """No second start in a frame, and no frame without a stop, that reaches the limit (questions 16 and 17)."""
    long = [(stop, closed) for stop, size, closed in frames(sequence) if size >= least]
    return all(closed for _, closed in long) and len(long) == len({stop for stop, _ in long}) and long


def genome(records, size, least):
    out = []
    while len(out) < records:
        sequence = pick("ACGT", size)
        if undisputed(sequence, least):
            out.append((f"seq{len(out)} note", sequence))
    return fa(*out)


def broken_fasta(good, rest):
    faults = {
        "empty file": ("5", ""), "only blank lines": ("5", "\n\n"), "text before the first record": ("8", "ACGT\n" + good),
        "record with no sequence": ("7", ">none\n" + good), "last record with no sequence": ("7", good + ">none\n"),
        "same name twice": ("6", good + good), "digit in sequence": ("11", good + ">odd\nACG1ACG\n"),
        "space inside sequence": ("11", good + ">odd\nACG ACG\n"),
    }
    return [Test(name, why, *rest(text), bad=True) for name, (why, text) in faults.items()]


def broken_fastq(rest):
    good = fq(("a", "ACGTACGT", "IIIIIIII"))
    faults = {
        "empty reads file": ("4", ""), "last read cut after sequence": ("1", good + "@b\nACGT\n"),
        "last read cut after plus": ("1", good + "@b\nACGT\n+\n"), "qualities cut short": ("1 2", good + "@b\nACGT\n+\nII\n"),
        "bad read in the middle": ("2", "@b\nACGT\n+\nII\n" + good), "too many qualities": ("2", good + "@b\nACGT\n+\nIIIIII\n"),
        "no plus line": ("1", good + "@b\nACGT\nIIII\nIIII\n"), "empty read": ("3", good + "@b\n\n+\n\n"),
    }
    return [Test(name, why, *rest(text), bad=True) for name, (why, text) in faults.items()]


def nonsense(args, files, at):
    """A word where a number belongs, one argument too few, and a missing file."""
    changed = [*args[:at], "x", *args[at + 1 :]]
    return [
        Test("a word for a number", "arguments", changed, files, True),
        Test("one argument too few", "arguments", args[:-1], files, True),
        Test("missing file", "arguments", args, {}, True),
    ]


def both_strands(text, site, offset, shape):
    """Right answers for a site that is on both strands, by either way of giving the cut on the opposite strand."""
    answers = []
    k, back = len(site), r.opposite(site)
    for cut_back in {offset, k - offset}:
        rows = [("id", "sites", "cuts", "fragments")]
        for name, s in r.fasta(text, "ACGT"):
            n = len(s)
            long = s + s[: k - 1] if shape == "circular" else s
            places = [(i, offset) for i in range(len(long) - k + 1) if long[i : i + k] == site]
            places += [(i, cut_back) for i in range(len(long) - k + 1) if long[i : i + k] == back]
            cuts = sorted({(i + o) % n for i, o in places})
            assert cuts and 0 not in cuts
            edges = [*cuts, cuts[0] + n] if shape == "circular" else [0, *cuts, n]
            sizes = sorted((b - a for a, b in zip(edges, edges[1:])), reverse=True)
            rows.append((name, len(places), ",".join(map(str, cuts)), ",".join(map(str, sizes))))
        answers.append(r.table(rows))
    return answers


def build():
    rng.seed(20261229)
    tests = {}

    def p01(text, q="20", n="5"):
        return [F("reads.fastq"), q, n], {"reads.fastq": text}

    tricky = fq(
        ("low inside", "ACGTACGTAC", "II##IIIIII"), ("low end", "ACGTACGTAC", "IIIIIIII##"), ("all low", "ACGTA", "#####"),
        ("below", "CCCCCCC", "IIIII44"), ("at sign", "ACGTACGT", "@@@@@@@@"), ("plus", "ACGTACGT", "++++++++"),
        ("top", "TTTTTT", "~~~~~~"),
    )
    tests["P01"] = [
        Test("mixed reads", "request", *p01(tricky)),
        Test("random reads", "request", *p01(reads(200, "ACGT"), "25", "20")),
        Test("no trimming", "request", *p01(reads(30, "ACGT"), "0", "1")),
        Test("quality equal to the limit", "15", *p01(fq(("edge", "GGGGGGG", "IIIII55"), ("a", "ACGTACT", "IIIIIII")))),
        Test("random reads with N", "13", *p01(reads(200, "ACGTACGTACGTN"), "25", "20")),
        Test("nothing kept", "14", *p01(tricky, "93", "50")),
        Test("lower case", "9", *p01(tricky.replace("ACGT", "acgt"))),
        Test("Windows line ends", "10", *p01(crlf(tricky))),
        Test("no final line end", "request", *p01(tricky.rstrip("\n"))),
        *broken_fastq(p01), *nonsense(*p01(tricky), 1),
    ]

    def p02(text, n="5"):
        return [F("genome.fasta"), n], {"genome.fasta": text}

    orf = "ATG" + "GCTAAAGATTGG" * 2 + "TAA"
    wild = genome(8, 900, 25)
    tests["P02"] = [
        Test("random genome", "request", *p02(wild, "25")),
        Test("short random sequences", "request", *p02(genome(12, 200, 10), "10")),
        Test("forward and reverse", "request", *p02(fa(("x", "CC" + orf + "C" + r.opposite(orf) + "G")))),
        Test("start again after a stop", "request", *p02(fa(("x", "ATGGCTTAAATGAAATAG")), "1")),
        Test("N in a codon", "18", *p02(fa(("x", "ATGGCTNNNGCTGCTTAA")))),
        Test("exactly the limit", "request", *p02(fa(("x", "ATGGCTGCTTAA")), "3")),
        Test("one below the limit", "request", *p02(fa(("x", "ATGGCTGCTTAA"), ("y", orf)), "4")),
        Test("a sequence shorter than a codon", "request", *p02(fa(("x", "AT"), ("y", orf)))),
        Test("a limit of 20 digits", "erratum 3", *p02(fa(("y", orf)), "1" + "0" * 19)),
        Test("lower case and wrapped", "9", *p02(fa(("x", orf.lower()), width=7))),
        Test("Windows line ends", "10", *p02(crlf(wild), "25")),
        *broken_fasta(fa(("x", orf)), p02), *nonsense(*p02(wild), 1),
    ]

    def p03(text):
        return [F("primers.tsv")], {"primers.tsv": text}

    primers = "".join(f"p{i}\t{pick('ACGT', rng.randint(12, 40))}\n" for i in range(60))
    tests["P03"] = [
        Test("random primers", "request", *p03(primers)),
        Test("self-complementary", "request", *p03("eco\tGGAATTCC\nlong\tATGCGCATATGCGCAT\nnot\tGGAATTCG\n")),
        Test("every kind of end", "request", *p03("at\tACGGTCAT\ngc\tGCGGTCAC\nmix\tACGGTCAC\nxim\tGCGGTCAT\n")),
        Test("one letter repeated", "request", *p03("a\tAAAAAAAAAAAA\nc\tCCCCCCCCCC\ng\tGGGGGGGGGG\nt\tTTTTTTTTTTTT\n")),
        Test("lower case", "9", *p03(primers.lower())),
        Test("Windows line ends", "10", *p03(crlf(primers))),
        Test("no final line end", "request", *p03(primers.rstrip("\n"))),
        Test("empty file", "4 5", *p03(""), bad=True),
        Test("a name with no primer", "7", *p03("a\tACGTACGTACGT\nb\n"), bad=True),
        Test("digit in a primer", "11", *p03("a\tACGTACGTACGT\nb\tACGT1ACGTACG\n"), bad=True),
        Test("missing file", "arguments", [F("primers.tsv")], {}, True), Test("no arguments", "arguments", [], {}, True),
    ]

    def p04(query, database, top="10"):
        return [F("query.fasta"), F("database.fasta"), top], {"query.fasta": query, "database.fasta": database}

    def relative(s):
        out = ""
        for letter in s:
            chance = rng.random()
            out += "" if chance < 0.05 else pick(AMINO, 1) if chance < 0.25 else letter
            if chance > 0.97:
                out += pick(AMINO, rng.randint(1, 8))
        return out

    q = pick(AMINO, 120)
    query = fa(("q", q))
    db = fa(*[(f"d{i} about", relative(q) if i % 3 == 0 else pick(AMINO, rng.randint(20, 200))) for i in range(40)])
    tests["P04"] = [
        Test("relatives and strangers", "request", *p04(query, db, "40")),
        Test("only the top 3", "request", *p04(query, db, "3")),
        Test("equal scores", "22", *p04(fa(("q", "MKTAYIAK")), fa(("z", "MKTAYIAK"), ("b", "TAY"), ("a", "MKTAYIAK")))),
        Test("one long gap", "request", *p04(query, fa(("a", q[:60] + pick(AMINO, 25) + q[60:]), ("b", q[:50] + q[62:])))),
        Test("gap of one", "request", *p04(fa(("q", "HEAGAWGHEEWWCCHH")), fa(("a", "HEAGAWGHEWWCCHH")))),
        Test("B, Z and X", "request", *p04(fa(("q", "MKBZXWWC")), fa(("a", "MKDEAWWC"), ("b", "MKBZXWWC")))),
        Test("lower case", "9", *p04(query.lower(), db.lower())),
        Test("Windows line ends", "10", *p04(crlf(query), crlf(db))),
        Test("a limit of 20 digits", "erratum 3", *p04(query, db, "1" + "0" * 19)),
        *broken_fasta(query, lambda text: p04(query, text)),
        Test("the letter ß in a protein", "11, erratum 2", *p04(query, fa(("a", q)) + ">odd\nMKTAßWWC\n"), bad=True),
        Test("empty query file", "5", *p04("", db), bad=True), *nonsense(*p04(query, db), 2),
    ]

    def p05(a, b):
        return [F("reference.fasta"), F("sample.fasta")], {"reference.fasta": a, "sample.fasta": b}

    sense = [c for c in r.CODONS if r.CODE[c] != "*"]
    old = [rng.choice(sense) for _ in range(150)]
    new = list(old)
    for i in rng.sample(range(150), 40):
        at = rng.randrange(3)
        new[i] = rng.choice([c for c in sense if c != old[i] and all(c[k] == old[i][k] for k in range(3) if k != at)])
    gene, changed = "ATG" + "".join(old) + "TGA", "ATG" + "".join(new) + "TGA"
    small = "ATGCGTTGGAAATAA"
    small_fa = fa(("r", small))
    tests["P05"] = [
        Test("random changes", "request", *p05(fa(("r", gene)), fa(("s", changed)))),
        Test("no changes", "request", *p05(fa(("r", gene)), fa(("s", gene)))),
        Test("two changes in one codon", "request", *p05(small_fa, fa(("s", "ATGCGTTGGCCATAA")))),
        Test("new stop", "request", *p05(small_fa, fa(("s", "ATGCGTTAGAAATAA")))),
        Test("stop lost", "request", *p05(small_fa, fa(("s", "ATGCGTTGGAAATAC")))),
        Test("one stop for another", "request", *p05(small_fa, fa(("s", "ATGCGTTGGAAATAG")))),
        Test("lower case and wrapped", "9", *p05(fa(("r", gene.lower()), width=10), fa(("s", changed)))),
        Test("Windows line ends", "10", *p05(crlf(fa(("r", gene))), crlf(fa(("s", changed))))),
        *broken_fasta(small_fa, lambda text: p05(small_fa, text)),
        Test("length not in threes", "31", *p05(fa(("r", small + "A")), fa(("s", small + "A"))), bad=True),
        Test("missing file", "arguments", *(lambda a, f: (a, {"reference.fasta": small_fa}))(*p05("", "")), bad=True),
        Test("one argument too few", "arguments", [F("reference.fasta")], {"reference.fasta": small_fa}, True),
    ]

    def p06(text):
        return [F("proteins.fasta")], {"proteins.fasta": text}

    many = fa(*[(f"p{i}", pick(AMINO, rng.randint(1, 400))) for i in range(40)])
    tests["P06"] = [
        Test("random proteins", "request", *p06(many)),
        Test("one letter each", "request", *p06(fa(*[(x, x) for x in "ACDEFGHIKLMNPQRSTVWY"]))),
        Test("odd and even numbers of C", "request", *p06(fa(("a", "C"), ("b", "CC"), ("c", "CCC"), ("d", "CCCCWY")))),
        Test("stop at the end", "request", *p06(fa(("a", "MKTW*"), ("b", "MKTW")))),
        Test("lower case", "9", *p06(many.lower())), Test("Windows line ends", "10", *p06(crlf(many))),
        *broken_fasta(fa(("x", "MKTW")), p06),
        Test("the letter ß in a protein", "11, erratum 2", *p06(">a\nMKTW\n>odd\nMKTAßWWC\n"), bad=True),
        Test("missing file", "arguments", [F("proteins.fasta")], {}, True), Test("no arguments", "arguments", [], {}, True),
    ]

    def p07(codes, text, most="1"):
        return [F("barcodes.tsv"), F("reads.fastq"), most], {"barcodes.tsv": codes, "reads.fastq": text}

    codes = "first\tACGTAC\nsecond\tACGTTT\nthird\tGGCCAA\nunused\tTTTTTT\n"

    def barcoded(starts, n=200):
        rows = [rng.choice(starts) + pick("ACGT", rng.randint(0, 30)) for _ in range(n)]
        return fq(*[(f"r{i}", s, "I" * len(s)) for i, s in enumerate(rows)])

    clear = barcoded(["ACGTAC", "ACGTTT", "GGCCAA", "GGCCAT", "CCGTAC", "CACACA"])
    ties = barcoded(["ACGTAC", "ACGTTT", "ACGTTC", "ACGTAT", "GGCCAA"])
    tests["P07"] = [
        Test("clear reads", "request", *p07(codes, clear)), Test("exact only", "request", *p07(codes, clear, "0")),
        Test("two mismatches", "request", *p07(codes, clear, "2")),
        Test("reads close to two barcodes", "29", *p07(codes, ties)),
        Test("one tied read", "29", *p07("a\tAAAA\nb\tAATT\n", fq(("r", "AAATGG", "IIIIII")))),
        Test("a read that is just the barcode", "request", *p07("a\tAAAA\n", fq(("r", "AAAA", "IIII")))),
        Test("lower case", "9", *p07(codes.lower(), clear.replace("ACGT", "acgt"))),
        Test("Windows line ends", "10", *p07(crlf(codes), crlf(clear))),
        *broken_fastq(lambda text: p07(codes, text)),
        Test("no barcodes", "4 5", *p07("", clear), bad=True), Test("a sample with no barcode", "7", *p07("a\n", clear), bad=True),
        *nonsense(*p07(codes, clear), 2),
    ]

    def p08(text, number="1"):
        return [F("genes.fasta"), number], {"genes.fasta": text}

    genes = fa(*[(f"g{i}", pick("ACGT", 3 * rng.randint(1, 200))) for i in range(12)])
    tests["P08"] = [
        Test("table 1", "request", *p08(genes)), Test("table 2", "request", *p08(genes, "2")),
        Test("table 11", "request", *p08(genes, "11")), Test("one codon", "request", *p08(fa(("a", "ATG")))),
        Test("codons with N", "32", *p08(fa(("a", "ATGNNNACNATGNTG")))),
        Test("lower case", "9", *p08(genes.lower())), Test("Windows line ends", "10", *p08(crlf(genes))),
        *broken_fasta(fa(("x", "ATGAAA")), p08),
        Test("length not in threes", "31", *p08(genes + ">odd\nATGA\n"), bad=True), *nonsense(*p08(genes), 1),
    ]

    def p09(text):
        return [F("sequences.fasta")], {"sequences.fasta": text}

    pool = [pick("ACGT", rng.choice([5, 59, 60, 61, 120, 200])) for _ in range(12)]
    copies = [(f"s{i} note", rng.choice([s, r.opposite(s)])) for i, s in enumerate(rng.choices(pool, k=50))]
    tests["P09"] = [
        Test("copies both ways round", "request", *p09(fa(*copies))),
        Test("the first is kept as given", "request", *p09(fa(("a", "TTTTG"), ("b", "CAAAA")))),
        Test("its own reverse complement", "request", *p09(fa(("a", "GAATTC"), ("b", "GAATTC")))),
        Test("reversed only, or complemented only", "request", *p09(fa(("a", "AACG"), ("b", "GCAA"), ("c", "TTGC"), ("d", "CGTT")))),
        Test("N is not A", "33", *p09(fa(("a", "ACGA"), ("b", "ACGN")))),
        Test("N on the opposite strand", "33", *p09(fa(("a", "ACGN"), ("b", "NCGT")))),
        Test("lower case", "9", *p09(fa(("a", "acgg"), ("b", "ACGG")))),
        Test("Windows line ends", "10", *p09(crlf(fa(*copies)))),
        *broken_fasta(fa(("x", "ACGG")), p09),
        Test("missing file", "arguments", [F("sequences.fasta")], {}, True), Test("no arguments", "arguments", [], {}, True),
    ]

    def p10(text, site="GAATTC", offset="1", shape="linear"):
        return [F("sequences.fasta"), site, offset, shape], {"sequences.fasta": text}

    plasmid = fa(*[(f"v{i}", pick("ACGT", rng.randint(20, 900))) for i in range(12)])
    eco = "GAATTC"
    back = fa(("a", "AAAAAAAAGCTGAGGTTTTTTTTTTT"))
    two = fa(("a", "AAACCTCAGCTTTTTAAAAAAGCTGAGGTTTTT"))
    tests["P10"] = [
        *[Test(f"four letters, {shape}", "request", *p10(plasmid, "GATC", "1", shape)) for shape in ("linear", "circular")],
        *[Test(f"ambiguous site, {shape}", "request", *p10(plasmid, "GRYC", "2", shape)) for shape in ("linear", "circular")],
        Test("two cuts", "request", *p10(fa(("a", "AAA" + eco + "CCCCC" + eco + "T")))),
        Test("no cuts", "request", *p10(fa(("a", "AAAAAAAAAA")))),
        Test("no cuts, circular", "request", *p10(fa(("a", "AAAAAAAAAA")), shape="circular")),
        Test("one cut, circular", "request", *p10(fa(("a", "AAA" + eco + "GG")), shape="circular")),
        Test("site across the join", "request", *p10(fa(("a", "TTCAAAAAGAA")), shape="circular")),
        Test("site across the join, linear", "request", *p10(fa(("a", "TTCAAAAAGAA")))),
        Test("lower case", "9", *p10(fa(("a", "aaagaattcgg")), "gaattc")),
        Test("Windows line ends", "10", *p10(crlf(plasmid), "GATC", "1")),
        Test("site only on the opposite strand", "erratum 1", *p10(back, "CCTCAGC", "2")),
        Test("a site on each strand", "erratum 1", *p10(two, "CCTCAGC", "2")),
        Test("a site on each strand, circular", "erratum 1", *p10(two, "CCTCAGC", "2", "circular")),
        *broken_fasta(fa(("x", "ACGG")), p10), *nonsense(*p10(plasmid), 2),
    ]

    for task, cases in tests.items():
        assert len({t.name for t in cases}) == len(cases), task
        for t in cases:
            given = [t.files.get(a) if isinstance(a, F) else a for a in t.args]
            if t.why == "erratum 1":
                t.want = both_strands(given[0], given[1], int(given[2]), given[3])
                continue
            if t.bad:
                if None not in given and len(given) == r.PIPELINES[task].__code__.co_argcount:
                    try:
                        r.PIPELINES[task](*given)
                    except r.Refuse:
                        continue
                    # The letter ß is erratum 2: the old reference accepts it.
                    assert "erratum 2" in t.why, (task, t.name)
                continue
            want = r.PIPELINES[task](*given)
            t.want = [want]
            if task == "P07":  # The example does not say if an ambiguous read keeps its barcode when bases are counted.
                size = len(t.files["barcodes.tsv"].split("\t")[1].split()[0])
                rows = [row.split("\t") for row in want.splitlines()]
                t.want.append(r.table([(a, n, int(b) - size * int(n)) if a == "ambiguous" else (a, n, b) for a, n, b in rows]))
            if task == "P04":  # Question 23: no protein that scores 0 in a fair test.
                everything = r.p04(given[0], given[1], "9999").count("\n") - 1
                assert everything == given[1].count(">"), t.name
            if task == "P10":  # Whether to list a cut at the very end or start is a choice.
                assert "\t0," not in want and "\t0\t" not in want.replace("\t0\t-\t", ""), t.name
    return tests


def probes():
    """Odd but real input. (task, question, arguments, files)"""
    one = lambda name, text, *rest: ([F(name), *rest], {name: text})
    two = lambda a, b, ta, tb, *rest: ([F(a), F(b), *rest], {a: ta, b: tb})
    gene = lambda a, b: two("reference.fasta", "sample.fasta", fa(("r", a)), fa(("s", b)))
    small = "ATGCGTTGGAAATAA"
    return [
        ("P02", 12, *one("genome.fasta", fa(("x", "ATGGCTGCRGCTGCTTAA")), "3")),
        ("P08", 12, *one("genes.fasta", fa(("x", "ATGGCRGCTTAA")), "1")),
        ("P10", 12, *one("sequences.fasta", fa(("x", "AAAGAATTCCCCRGAATTYAAA")), "GAATTC", "1", "linear")),
        ("P02", 16, *one("genome.fasta", fa(("x", "ATGGCTGCTATGGCTGCTGCTTAG")), "3")),
        ("P02", 17, *one("genome.fasta", fa(("x", "ATGGCTGCTGCTGCTGCT")), "3")),
        ("P03", 19, *one("primers.tsv", "a\tACGTNACGTTGCA\n")),
        ("P03", 20, *one("primers.tsv", "a\tACGTA\n")),
        ("P04", 21, *two("query.fasta", "database.fasta", fa(("q", "MKUAWWCHU")), fa(("a", "MKUAWWCHU"), ("b", "MKCAWWCHC")), "5")),
        ("P04", 23, *two("query.fasta", "database.fasta", fa(("q", "WWWW")), fa(("a", "PPPP"), ("b", "WWW")), "5")),
        ("P05", 24, *gene("CTG" + small[3:], "CTG" + small[3:9] + "GAATAA")),
        ("P05", 25, *gene("ATGTAATGGAAATAA", "ATGTAATGGGAATAA")),
        ("P05", 26, *gene("ATGCGTTGGAAACCCTAA", "ATGCGTAAACCCTAA")),
        ("P05", 27, *gene(small, "ATGTAATGGGAATAA")),
        ("P06", 28, *one("proteins.fasta", fa(("x", "MKXTW")))),
        ("P07", 30, *two("barcodes.tsv", "reads.fastq", "a\tAAAA\nb\tCCCC\n", fq(("r", "NAAATT", "IIIIII"), ("s", "NNAATT", "IIIIII")), "1")),
    ]


if __name__ == "__main__":
    for task, cases in build().items():
        print(task, sum(not t.bad for t in cases), "good,", sum(t.bad for t in cases), "to refuse")
    print(len(probes()), "probes")
