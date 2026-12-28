"""The hidden tests: a name, the requirements it covers, the arguments and the files.

`F("name")` in the arguments is a file. Whether to refuse, and the right output, come from
reference.py. `bad=True` states that we expect a refusal, so a slip in either place is noticed.
"""

import random
from dataclasses import dataclass, field


class F(str):
    """The name of an input file."""


@dataclass
class Case:
    name: str
    covers: str
    args: list
    files: dict = field(default_factory=dict)
    bad: bool = False


rng = random.Random(20261228)


def dna(n, letters="ACGT"):
    return "".join(rng.choices(letters, k=n))


def protein(n):
    return dna(n, "ARNDCQEGHILKMFPSTWYV")


def fa(*records, width=70):
    return "".join(
        f">{name}\n" + "".join(s[i : i + width] + "\n" for i in range(0, len(s), width)) for name, s in records
    )


def fq(*reads):
    return "".join(f"@{name}\n{s}\n+\n{q}\n" for name, s, q in reads)


def random_reads(n, longest=80):
    reads = []
    for i in range(n):
        size = rng.randint(1, longest)
        quality = "".join(chr(33 + max(0, min(60, int(rng.gauss(38 - 30 * k / longest, 6))))) for k in range(size))
        reads.append((f"r{i} x", dna(size, "ACGTACGTACGTN"), quality))
    return fq(*reads)


def fasta_faults(good, bad_letter, rest):
    """FASTA files that every program must refuse. `rest` puts the file among the arguments."""
    faults = {
        "empty file": "", "only blank lines": "\n\n", "text before first record": "ACGT\n" + good,
        "empty id": good.replace(">", "> ", 1), "record with no sequence": ">none\n" + good,
        "last record with no sequence": good + ">none\n", "same id twice": good + good,
        "letter not allowed": good + f">odd\nACG{bad_letter}ACG\n", "digit in sequence": good + ">odd\nACG1ACG\n",
        "space inside sequence": good + ">odd\nACG ACG\n",
    }
    return [
        Case(name, "R1" if name == "letter not allowed" else "G3 FASTA", *rest(text), bad=True)
        for name, text in faults.items()
    ]


def fastq_faults(rest):
    good = fq(("a", "ACGTACGT", "IIIIIIII"))
    faults = {
        "empty reads file": "", "last read cut after sequence": good + "@b\nACGT\n",
        "last read cut after plus": good + "@b\nACGT\n+\n", "qualities cut short": good + "@b\nACGT\n+\nII\n",
        "too many qualities": good + "@b\nACGT\n+\nIIIIII\n", "no plus line": good + "@b\nACGT\nIIII\nIIII\n",
        "name without @": good + "b\nACGT\n+\nIIII\n", "bad base": good + "@b\nACXT\n+\nIIII\n",
        "space in qualities": good + "@b\nACGT\n+\nII I\n", "empty read": good + "@b\n\n+\n\n",
        "blank line between reads": good + "\n" + good.replace("@a", "@b"),
    }
    return [Case(name, "G3 FASTQ", *rest(text), bad=True) for name, text in faults.items()]


def bad_numbers(values, make):
    return [Case(f"argument {value!r}", "G3 arguments", *make(value), bad=True) for value in values]


def build():
    cases = {}

    # ---- P01 ----
    def reads_with(text, q="20", n="5"):
        return [F("reads.fastq"), q, n], {"reads.fastq": text}

    tricky = fq(
        ("low inside", "ACGTACGTAC", "II##IIIIII"), ("low end", "ACGTACGTAC", "IIIIIIII##"),
        ("all low", "ACGTA", "#####"), ("edge", "GGGGGGG", "IIIII55"), ("below", "CCCCCCC", "IIIII44"),
        ("at sign", "ACGTACGT", "@@@@@@@@"), ("plus", "ACGTACGT", "++++++++"), ("top", "TTTTTT", "~~~~~~"),
    )
    cases["P01"] = [
        Case("mixed reads", "R2 R3 R4 R5 R6", *reads_with(tricky)),
        Case("random reads", "R2 R3 R4 R5 R6", *reads_with(random_reads(200), "25", "20")),
        Case("no trimming", "R1 R2 R3", *reads_with(random_reads(30), "0", "1")),
        Case("highest quality", "R1 R2", *reads_with(tricky, "93", "1")),
        Case("nothing kept", "R3 R7", *reads_with(tricky, "93", "50")),
        Case("only N kept", "R6 R7", *reads_with(fq(("n", "NNNNNN", "IIIIII")))),
        Case("lower case", "FASTQ R6", *reads_with(tricky.replace("ACGT", "acgt"))),
        Case("Windows line ends", "G4", *reads_with(tricky.replace("\n", "\r\n"))),
        Case("no final line end", "G4", *reads_with(tricky.rstrip("\n"))),
        Case("one blank line at the end", "FASTQ", *reads_with(tricky + "\n")),
        *fastq_faults(reads_with),
        *bad_numbers(["-1", "94", "x", "2.5", ""], lambda v: reads_with(tricky, v)),
        *bad_numbers(["0", "-3", "five"], lambda v: reads_with(tricky, "20", v)),
        Case("missing file", "G3", [F("absent.fastq"), "20", "5"], bad=True),
        Case("too few arguments", "G3", [F("reads.fastq"), "20"], {"reads.fastq": tricky}, bad=True),
        Case("too many arguments", "G3", [F("reads.fastq"), "20", "5", "9"], {"reads.fastq": tricky}, bad=True),
    ]

    # ---- P02 ----
    def genome_with(text, n="5"):
        return [F("genome.fasta"), n], {"genome.fasta": text}

    orf = "ATG" + "GCTAAAGATTGG" * 2 + "TAA"
    from reference import opposite

    genome = fa(("one two", dna(3000)), ("second", dna(1501)), ("third", dna(998, "ACGTN")))
    cases["P02"] = [
        Case("random genome", "R2 R3 R5 R6 R7", *genome_with(genome, "10")),
        Case("forward and reverse", "R2 R6", *genome_with(fa(("x", "CC" + orf + "C" + opposite(orf) + "G")))),
        Case("nested starts", "R3", *genome_with(fa(("x", "ATGGCTATGGCTGCTATGGCTGCTTAG")), "1")),
        Case("start again after a stop", "R3", *genome_with(fa(("x", "ATGGCTTAAATGAAATAG")), "1")),
        Case("no stop", "R3 R8", *genome_with(fa(("x", "ATGGCTGCTGCTGCTGCT")), "1")),
        Case("N in codons", "R4", *genome_with(fa(("x", "ATGGCNNNNGCTTANGCTTAA")), "1")),
        Case("exactly the minimum", "R5", *genome_with(fa(("x", "ATGGCTGCTTAA")), "3")),
        Case("one below the minimum", "R5", *genome_with(fa(("x", "ATGGCTGCTTAA")), "4")),
        Case("shorter than a codon", "R8", *genome_with(fa(("x", "AT"), ("y", orf)))),
        Case("lower case and wrapped", "FASTA", *genome_with(fa(("x", orf.lower()), width=7))),
        Case("Windows line ends", "G4", *genome_with(genome.replace("\n", "\r\n"), "30")),
        Case("no final line end", "G4", *genome_with(genome.rstrip("\n"), "30")),
        *fasta_faults(fa(("x", orf)), "R", genome_with),
        *bad_numbers(["0", "-1", "ten", "1.5"], lambda v: genome_with(genome, v)),
        Case("missing file", "G3", [F("absent.fasta"), "5"], bad=True),
        Case("too few arguments", "G3", [F("genome.fasta")], {"genome.fasta": genome}, bad=True),
    ]

    # ---- P03 ----
    def primers_with(text):
        return [F("primers.tsv")], {"primers.tsv": text}

    primers = "".join(f"p{i}\t{dna(rng.randint(8, 40))}\n" for i in range(60))
    odd = {
        "one column": "a\tACGTACGTA\nb\n", "three columns": "a\tACGTACGTA\tx\n", "empty name": "\tACGTACGTA\n",
        "repeated name": "a\tACGTACGTA\na\tACGTTTTTT\n", "too short": "a\tACGTACG\n", "has an N": "a\tACGTNACGT\n",
        "RNA": "a\tACGUACGUA\n", "no primers": "\n", "empty file": "", "empty sequence": "a\t\n",
        "space instead of tab": "a ACGTACGTA\n",
    }
    cases["P03"] = [
        Case("random primers", "R2 R3 R5 R6", *primers_with(primers)),
        Case("self complementary", "R4 R5", *primers_with("eco\tGGAATTCC\nlong\tATGCGCATATGCGCAT\nnot\tGGAATTCG\n")),
        Case("every kind of end", "R5", *primers_with("at\tACGGTCAT\ngc\tGCGGTCAC\nmix\tACGGTCAC\nxim\tGCGGTCAT\n")),
        Case("one letter repeated", "R3 R5", *primers_with("a\tAAAAAAAA\nc\tCCCCCCCCCC\ng\tGGGGGGGGGG\nt\tTTTTTTTT\n")),
        Case("lower case", "R1", *primers_with(primers.lower())),
        Case("blank lines", "R1", *primers_with(primers.replace("\n", "\n\n"))),
        Case("Windows line ends", "G4", *primers_with(primers.replace("\n", "\r\n"))),
        Case("no final line end", "G4", *primers_with(primers.rstrip("\n"))),
        *[Case(name, "R1", *primers_with(text), bad=True) for name, text in odd.items()],
        Case("missing file", "G3", [F("absent.tsv")], bad=True), Case("no arguments", "G3", [], bad=True),
    ]

    # ---- P04 ----
    def search_with(query, database, top="10"):
        return [F("query.fasta"), F("database.fasta"), top], {"query.fasta": query, "database.fasta": database}

    def relative(s):
        """A copy with changes, insertions and deletions."""
        out = ""
        for letter in s:
            chance = rng.random()
            out += "" if chance < 0.05 else protein(1) if chance < 0.25 else letter
            if chance > 0.97:
                out += protein(rng.randint(1, 8))
        return out or "A"

    query = protein(120)
    db = [(f"d{i} about", relative(query) if i % 3 == 0 else protein(rng.randint(5, 200))) for i in range(40)]
    big = protein(400)
    cases["P04"] = [
        Case("relatives and strangers", "R3 R4", *search_with(fa(("q", query)), fa(*db), "40")),
        Case("only the top 3", "R5", *search_with(fa(("q", query)), fa(*db), "3")),
        Case("equal scores", "R4", *search_with(fa(("q", "MKTAYIAK")), fa(("z", "MKTAYIAK"), ("b", "WW"), ("a", "MKTAYIAK")))),
        Case("no hits", "R5", *search_with(fa(("q", "WWWW")), fa(("a", "PPPP")))),
        Case("one hit scores 0", "R5", *search_with(fa(("q", "WWWW")), fa(("a", "PPPP"), ("b", "WW")))),
        Case("one long gap", "R3", *search_with(fa(("q", query)), fa(("a", query[:60] + protein(25) + query[60:]), ("b", query[:50] + query[62:])))),
        Case("gap of one", "R3", *search_with(fa(("q", "HEAGAWGHEEWWCCHH")), fa(("a", "HEAGAWGHEWWCCHH")))),
        Case("U and O", "R2", *search_with(fa(("q", "MKUOWWCHU")), fa(("a", "MKUOWWCHU"), ("b", "MKXXWWCHX")))),
        Case("B, Z, X and *", "R2", *search_with(fa(("q", "MKBZXWW*C")), fa(("a", "MKDEAWW*C"), ("b", "MKBZXWW*C")))),
        Case("score above 32767", "R6", *search_with(fa(("q", "W" * 3100)), fa(("a", "W" * 3050), ("b", "WWW")))),
        Case("400 letters against 50", "R7", *search_with(fa(("q", big)), fa(*[(f"s{i}", protein(400)) for i in range(50)]), "5")),
        Case("lower case", "FASTA", *search_with(fa(("q", query.lower())), fa(*db).lower())),
        Case("Windows line ends", "G4", *search_with(fa(("q", query)).replace("\n", "\r\n"), fa(*db).replace("\n", "\r\n"))),
        Case("no final line end", "G4", *search_with(fa(("q", query)).rstrip("\n"), fa(*db).rstrip("\n"))),
        *fasta_faults(fa(("x", query)), "J", lambda text: search_with(fa(("q", query)), text)),
        Case("two queries", "R1", *search_with(fa(("q", query), ("r", query)), fa(*db)), bad=True),
        Case("empty query file", "R1", *search_with("", fa(*db)), bad=True),
        *bad_numbers(["0", "-1", "all", "2.0"], lambda v: search_with(fa(("q", query)), fa(*db), v)),
        Case("missing database", "G3", [F("query.fasta"), F("absent.fasta"), "3"], {"query.fasta": fa(("q", query))}, bad=True),
        Case("too few arguments", "G3", *(lambda a, f: (a[:2], f))(*search_with(fa(("q", query)), fa(*db))), bad=True),
    ]

    # ---- P05 ----
    def genes_with(a, b):
        return [F("reference.fasta"), F("sample.fasta")], {"reference.fasta": a, "sample.fasta": b}

    from reference import CODE, CODONS

    sense = [c for c in CODONS if CODE[c] != "*"]
    gene = "ATG" + "".join(rng.choices(sense, k=120)) + "TGA"
    changed = "".join(rng.choice("ACGT") if rng.random() < 0.08 else x for x in gene)
    small = "ATGCGTTGGAAATAA"
    a_gene = fa(("ref", gene))
    cases["P05"] = [
        Case("random changes", "R4 R5 R6 R7", *genes_with(a_gene, fa(("s", changed)))),
        Case("no changes", "R4", *genes_with(a_gene, a_gene)),
        Case("each effect", "R6", *genes_with(fa(("r", small)), fa(("s", "TTGCGATAGAGATAC")))),
        Case("synonymous stop", "R6", *genes_with(fa(("r", small)), fa(("s", "ATGCGTTGGAAATAG")))),
        Case("start codon becomes a stop", "R6", *genes_with(fa(("r", small)), fa(("s", "TAGCGTTGGAAATAA")))),
        Case("changes after a new stop", "R7", *genes_with(fa(("r", small)), fa(("s", "ATGTAATGGGAATAA")))),
        Case("lower case and wrapped", "FASTA", *genes_with(fa(("r", gene.lower()), width=10), fa(("s", changed)))),
        Case("Windows line ends", "G4", *genes_with(a_gene.replace("\n", "\r\n"), fa(("s", changed)).replace("\n", "\r\n"))),
        *fasta_faults(fa(("x", small)), "N", lambda text: genes_with(fa(("r", small)), text)),
        Case("two samples", "R1", *genes_with(fa(("r", small)), fa(("s", small), ("t", small))), bad=True),
        Case("length not in threes", "R2", *genes_with(fa(("r", small + "A")), fa(("s", small + "A"))), bad=True),
        Case("no start codon", "R2", *genes_with(fa(("r", "CTG" + small[3:])), fa(("s", small))), bad=True),
        Case("no stop codon", "R2", *genes_with(fa(("r", small[:-3])), fa(("s", small[:-3]))), bad=True),
        Case("stop inside", "R2", *genes_with(fa(("r", "ATGTAATGGAAATAA")), fa(("s", small))), bad=True),
        Case("different lengths", "R3", *genes_with(fa(("r", small)), fa(("s", small + "AAA"))), bad=True),
        Case("missing file", "G3", [F("reference.fasta"), F("absent.fasta")], {"reference.fasta": fa(("r", small))}, bad=True),
    ]

    # ---- P06 ----
    def proteins_with(text):
        return [F("proteins.fasta")], {"proteins.fasta": text}

    many = fa(*[(f"p{i}", protein(rng.randint(1, 400))) for i in range(40)])
    cases["P06"] = [
        Case("random proteins", "R2 R3 R4 R5", *proteins_with(many)),
        Case("one letter each", "R3 R4", *proteins_with(fa(*[(x, x) for x in "ACDEFGHIKLMNPQRSTVWY"]))),
        Case("odd and even C", "R5", *proteins_with(fa(("a", "C"), ("b", "CC"), ("c", "CCC"), ("d", "CCCCWY")))),
        Case("stop at the end", "R1", *proteins_with(fa(("a", "MKTW*"), ("b", "MKTW")))),
        Case("rounds to zero", "R6", *proteins_with(fa(("a", "IR"), ("b", "G" + "IR" * 4500), ("c", "GA" + "IR" * 50)))),
        Case("lower case", "FASTA", *proteins_with(many.lower())),
        Case("Windows line ends", "G4", *proteins_with(many.replace("\n", "\r\n"))),
        *fasta_faults(fa(("x", "MKTW")), "B", proteins_with),
        Case("only a stop", "R1", *proteins_with(">a\n*\n"), bad=True),
        Case("stop in the middle", "R1", *proteins_with(">a\nMK*TW\n"), bad=True),
        Case("two stops", "R1", *proteins_with(">a\nMKTW**\n"), bad=True),
        Case("missing file", "G3", [F("absent.fasta")], bad=True), Case("no arguments", "G3", [], bad=True),
    ]

    # ---- P07 ----
    def barcodes_with(codes, reads, most="1"):
        return [F("barcodes.tsv"), F("reads.fastq"), most], {"barcodes.tsv": codes, "reads.fastq": reads}

    codes = "first\tACGTAC\nsecond\tACGTTT\nthird sample\tGGCCAA\nunused\tTTTTTT\n"
    starts = ["ACGTAC", "ACGTTT", "GGCCAA", "GGCCAT", "ACGTTC", "ACNTAC", "CCCCCC", "ACG"]
    mixed = "".join(fq((f"r{i}", s, "I" * len(s))) for i, s in enumerate(rng.choice(starts) + dna(rng.randint(0, 30)) for _ in range(200)))
    odd = {
        "one column": "a\n", "three columns": "a\tACG\tx\n", "empty name": "\tACG\n", "repeated name": "a\tACG\na\tTTT\n",
        "repeated barcode": "a\tACG\nb\tacg\n", "different lengths": "a\tACG\nb\tACGT\n", "N in barcode": "a\tACN\n",
        "no barcodes": "\n", "empty barcode": "a\t\n",
    }
    cases["P07"] = [
        Case("mixed reads", "R3 R4 R5 R6 R7 R8", *barcodes_with(codes, mixed)),
        Case("exact only", "R2 R4", *barcodes_with(codes, mixed, "0")),
        Case("two mismatches", "R4 R5", *barcodes_with(codes, mixed, "2")),
        Case("more mismatches than letters", "R4 R5", *barcodes_with(codes, mixed, "99")),
        Case("tie", "R5", *barcodes_with("a\tAAAA\nb\tAATT\n", fq(("r", "AAATGG", "IIIIII")))),
        Case("N is a mismatch", "R3", *barcodes_with("a\tAAAA\n", fq(("r", "NAAA", "IIII"), ("s", "NNAA", "IIII")))),
        Case("read just the barcode", "R6 R7", *barcodes_with("a\tAAAA\n", fq(("r", "AAAA", "IIII"), ("s", "AAA", "III")))),
        Case("lower case", "R1 FASTQ", *barcodes_with(codes.lower(), mixed.replace("ACGT", "acgt"))),
        Case("Windows line ends", "G4", *barcodes_with(codes.replace("\n", "\r\n"), mixed.replace("\n", "\r\n"))),
        *[Case(name, "R1", *barcodes_with(text, mixed), bad=True) for name, text in odd.items()],
        *fastq_faults(lambda text: barcodes_with(codes, text)),
        *bad_numbers(["-1", "x", "1.0"], lambda v: barcodes_with(codes, mixed, v)),
        Case("missing file", "G3", [F("barcodes.tsv"), F("absent.fastq"), "1"], {"barcodes.tsv": codes}, bad=True),
    ]

    # ---- P08 ----
    def codons_with(text, number="1"):
        return [F("genes.fasta"), number], {"genes.fasta": text}

    genes = fa(*[(f"g{i}", dna(3 * rng.randint(1, 200))) for i in range(12)])
    cases["P08"] = [
        Case("table 1", "R2 R3 R4 R5", *codons_with(genes)), Case("table 2", "R4 R6", *codons_with(genes, "2")),
        Case("table 11", "R4 R6", *codons_with(genes, "11")),
        Case("one codon", "R3 R5", *codons_with(fa(("a", "ATG")))),
        Case("RNA", "R1", *codons_with(genes.replace("T", "U"), "2")),
        Case("N", "R2", *codons_with(fa(("a", "ATGNNNACNATGNTG")))),
        Case("only N", "R2 R5", *codons_with(fa(("a", "NNN")))),
        Case("lower case", "FASTA", *codons_with(genes.lower())),
        Case("Windows line ends", "G4", *codons_with(genes.replace("\n", "\r\n"))),
        *fasta_faults(fa(("x", "ATGAAA")), "RT", codons_with),
        Case("length not in threes", "R1", *codons_with(genes + ">odd\nATGA\n"), bad=True),
        *bad_numbers(["3", "0", "x", "-1"], lambda v: codons_with(genes, v)),
        Case("missing file", "G3", [F("absent.fasta"), "1"], bad=True),
    ]

    # ---- P09 ----
    def set_with(text):
        return [F("sequences.fasta")], {"sequences.fasta": text}

    pool = [dna(rng.choice([1, 5, 59, 60, 61, 120, 200]), "ACGTACGTACGTRYSWKMBDHVN") for _ in range(12)]
    copies = [(f"s{i} note", rng.choice([s, opposite(s)])) for i, s in enumerate(rng.choices(pool, k=50))]
    cases["P09"] = [
        Case("copies both ways round", "R2 R4 R5", *set_with(fa(*copies))),
        Case("first one is kept as given", "R5", *set_with(fa(("a", "TTTTG"), ("b", "CAAAA")))),
        Case("its own reverse complement", "R2", *set_with(fa(("a", "GAATTC"), ("b", "GAATTC")))),
        Case("ambiguity codes", "R2", *set_with(fa(("a", "ARYKMBDHVSWN"), ("b", opposite("ARYKMBDHVSWN"))))),
        Case("N is not A", "R3", *set_with(fa(("a", "ACGA"), ("b", "ACGN")))),
        Case("reversed or complemented only", "R2", *set_with(fa(("a", "AACG"), ("b", "GCAA"), ("c", "TTGC"), ("d", "CGTT")))),
        Case("exact line lengths", "R5", *set_with(fa(("a", dna(60)), ("b", dna(120)), ("c", dna(121))))),
        Case("lower case", "FASTA R5", *set_with(fa(("a", "acgg"), ("b", "ACGG")))),
        Case("Windows line ends", "G4", *set_with(fa(*copies).replace("\n", "\r\n"))),
        *fasta_faults(fa(("x", "ACGG")), "U", set_with),
        Case("missing file", "G3", [F("absent.fasta")], bad=True), Case("no arguments", "G3", [], bad=True),
    ]

    # ---- P10 ----
    def cut_with(text, site="GAATTC", offset="1", shape="linear"):
        return [F("sequences.fasta"), site, offset, shape], {"sequences.fasta": text}

    plasmid = fa(*[(f"v{i}", dna(rng.randint(3, 900))) for i in range(12)])
    eco = "GAATTC"
    cases["P10"] = [
        *[Case(f"short site, {shape}", "R3 R4 R7", *cut_with(plasmid, "GRYC", "2", shape)) for shape in ("linear", "circular")],
        Case("two cuts", "R5 R7", *cut_with(fa(("a", "AAA" + eco + "CCCCC" + eco + "T")))),
        Case("no cuts", "R5 R7", *cut_with(fa(("a", "AAAA")))),
        Case("no cuts, circular", "R6", *cut_with(fa(("a", "AAAA")), shape="circular")),
        Case("one cut, circular", "R6", *cut_with(fa(("a", "AAA" + eco)), shape="circular")),
        Case("site across the join", "R3 R4", *cut_with(fa(("a", "TTCAAAAAGAA")), shape="circular")),
        Case("site across the join, linear", "R3", *cut_with(fa(("a", "TTCAAAAAGAA")))),
        Case("cut at each end", "R5", *cut_with(fa(("a", "GATCAAGATC")), "GATC", "0")),
        Case("cut at the far end", "R5", *cut_with(fa(("a", "GATCAAGATC")), "GATC", "4")),
        Case("cut at the join", "R4", *cut_with(fa(("a", "GATCAAGATC")), "GATC", "4", "circular")),
        Case("overlapping sites", "R3", *cut_with(fa(("a", "CAAAAC")), "AA", "1")),
        Case("overlapping, circular", "R3", *cut_with(fa(("a", "AAAA")), "AA", "1", "circular")),
        Case("site longer than sequence", "R3", *cut_with(fa(("a", "GAAT")), shape="circular")),
        Case("site as long as sequence", "R3", *cut_with(fa(("a", "TTCGAA")), shape="circular")),
        Case("ambiguous sequence", "R2", *cut_with(fa(("a", "GATCRGNTCRGRTCAGRYC")), "GRYC", "2")),
        Case("N in site", "R2", *cut_with(fa(("a", "GANTCGAATCGARTC")), "GANTC", "1")),
        Case("lower case", "R1", *cut_with(fa(("a", "aaagaattcgg")), "gaattc")),
        Case("Windows line ends", "G4", *cut_with(plasmid.replace("\n", "\r\n"), "GRYC", "2")),
        *fasta_faults(fa(("x", "ACGG")), "U", cut_with),
        Case("bad letter in site", "R1", *cut_with(plasmid, "GAXTC"), bad=True),
        Case("empty site", "R1", *cut_with(plasmid, "", "0"), bad=True),
        Case("offset too big", "R1", *cut_with(plasmid, "GAATTC", "7"), bad=True),
        Case("offset below zero", "R1", *cut_with(plasmid, "GAATTC", "-1"), bad=True),
        Case("unknown shape", "R1", *cut_with(plasmid, shape="round"), bad=True),
        Case("missing file", "G3", [F("absent.fasta"), "GATC", "0", "linear"], bad=True),
    ]
    return cases


# ---- One small worked example for each task, given to the agents. ----
EXAMPLES = {
    "P01": ([F("reads.fastq"), "20", "5"], {"reads.fastq": fq(("read1", "ACGTACGTAA", "IIIIIIII#!"), ("read2", "GGNCA", "IIII#"), ("read3", "TTGCAG", "BCDEFG"))}),
    "P02": ([F("genome.fasta"), "3"], {"genome.fasta": fa(("seq1 demo", "CCATGGCTGAAAAATAGCCTTATTTCGCTTTCATGG"), ("seq2", "ACGT"))}),
    "P03": ([F("primers.tsv")], {"primers.tsv": "forward\tATGGCTGAAAAACTGGCA\nsite\tAAGAATTCTT\n"}),
    "P04": ([F("query.fasta"), F("database.fasta"), "2"], {"query.fasta": fa(("mine", "HEAGAWGHEE")), "database.fasta": fa(("far", "CCCC"), ("near", "PAWHEAE"), ("same", "HEAGAWGHEE"))}),
    "P05": ([F("reference.fasta"), F("sample.fasta")], {"reference.fasta": fa(("gene", "ATGGCTCGTTGGTAA")), "sample.fasta": fa(("patient", "ATGGCACATTGGTAA"))}),
    "P06": ([F("proteins.fasta")], {"proteins.fasta": fa(("one first", "MKWVTFISLLFLFSSAYS"), ("two", "MCCYW*"))}),
    "P07": ([F("barcodes.tsv"), F("reads.fastq"), "1"], {"barcodes.tsv": "liver\tACGT\nheart\tTTAA\n", "reads.fastq": fq(("a", "ACGTGGGG", "IIIIIIII"), ("b", "TTACCC", "IIIIII"), ("c", "GGGGGG", "IIIIII"))}),
    "P08": ([F("genes.fasta"), "1"], {"genes.fasta": fa(("g1", "ATGGCTGCCTAA"), ("g2", "ATGGCNTGA"))}),
    "P09": ([F("sequences.fasta")], {"sequences.fasta": fa(("a first", "ACGGT"), ("b", "TTTT"), ("c", "ACCGT"))}),
    "P10": ([F("sequences.fasta"), "GAATTC", "1", "linear"], {"sequences.fasta": fa(("p1", "AAAGAATTCCCCCGAATTCTT"), ("p2", "ACGT"))}),
}
