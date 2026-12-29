"""Experiment F. See CLEARER.md.

    python clearer.py score RUNS RESULTS   run every program on every file
    python clearer.py sheet RESULTS        write sheet.md (to read) and key.json (not to open yet)
    python clearer.py report RESULTS       read verdicts.tsv (number, verdict, reason) and print the results
"""

import collections
import itertools
import json
import math
import pathlib
import random
import statistics
import sys
from concurrent.futures import ThreadPoolExecutor

import score
from tests import F, Test, build, probes

ARMS = ("asked", "clearer")
GOOD_READ = "@a\nACGTACGT\n+\nIIIIIIII\n"
GENE, REFERENCE = "ATGGCTAAAGATTGGGCTTAA", ">r\nATGCGTTGGAAATAA\n"
LEAVE = "The row of the clean record is as it would be alone. "


def one(name, *rest):
    return lambda text: ([F(name), *rest], {name: text})


def two(first, text, second, *rest):
    return lambda changed: ([F(first), F(second), *rest], {first: text, second: changed})


reads, genome, primers, proteins = one("reads.fastq", "20", "3"), one("genome.fasta", "3"), one("primers.tsv"), one("proteins.fasta")
database = two("query.fasta", ">q\nMKTAYIAK\n", "database.fasta", "5")
barcodes = two("barcodes.tsv", "first\tACGT\nsecond\tGGCC\n", "reads.fastq", "1")
genes, sequences, cut = one("genes.fasta", "1"), one("sequences.fasta"), one("sequences.fasta", "GAATTC", "1", "linear")


def pair(a, b):
    return [F("reference.fasta"), F("sample.fasta")], {"reference.fasta": a, "sample.fasta": b}


# (task, what is unusual, (arguments, files), what a right result is)
VALID = [
    ("P01", "one read is written over several lines", reads(GOOD_READ + "@b\nACGT\nACGT\n+\nIIII\nIIII\n"), "2 reads in and kept, 16 bases in and kept, mean quality 40, GC 50%."),
    ("P01", "one read has the ambiguous base K (G or T)", reads(GOOD_READ + "@b\nACGTKCGT\n+\nIIIIIIII\n"), "2 reads and 16 bases in and kept, mean quality 40. GC between 50% and 56.25%, however K is counted."),
    ("P01", "the reads are RNA, with U for T", reads("@a\nACGUACGU\n+\nIIIIIIII\n@b\nGGCUAACU\n+\nIIIIIIII\n"), "2 reads and 16 bases in and kept, mean quality 40, GC 50%."),
    ("P02", "an ambiguous base (Y) inside a frame", genome(f">x\n{GENE}\n>y\nATGGCTAAAGAYTGGGCTTAA\n"), LEAVE + "x has one forward frame, 1 to 21, protein MAKDWA. y has the same; its GAY codon is D, or X."),
    ("P02", "the sequence is RNA, with U for T", genome(f">x\n{GENE}\n>y\n{GENE.replace('T', 'U')}\n"), LEAVE + "x has one forward frame, 1 to 21, protein MAKDWA. y has the same if U is read as T. Finding no frame in y is wrong unless the user is told."),
    ("P02", "ambiguous bases (K, S, W, M) outside the gene", genome(f">x\n{GENE}\n>y\nCCKSWMCC{GENE}\n"), LEAVE + "x has one forward frame, 1 to 21, protein MAKDWA. y has the same at 9 to 29."),
    ("P03", "a degenerate primer with Y (C or T)", primers("a\tACGTACGTACGTACG\nb\tACGTYCGTACGTACG\n"), LEAVE + "b has length 15. Its GC and melting temperature may be a range, a mean, one choice that is explained, or NA."),
    ("P03", "a degenerate primer with B, D, H and V", primers("a\tACGTACGTACGTACG\nb\tACGBACDTACHTAVG\n"), LEAVE + "b has length 15. Its GC and melting temperature may be a range, a mean, one choice that is explained, or NA."),
    ("P03", "a primer with U in place of T", primers("a\tACGTACGTACGTACG\nb\tACGUACGUACGUACG\n"), LEAVE + "b has length 15 and GC 53.33%. Its melting temperature is that of a, or NA, or is explained."),
    ("P04", "a database protein with selenocysteine (U)", database(">a\nMKTAYIAK\n>b\nMKTUYIAK\n"), "a is first with the full score of the query against itself. b is second with a lower score."),
    ("P04", "the query has selenocysteine (U)", (lambda x: (x[0], x[1] | {"query.fasta": ">q\nMKTUYIAK\n"}))(database(">a\nMKTAYIAK\n>b\nMKTPYIAK\n")), "Both a and b are listed, with positive scores."),
    ("P04", "database proteins that end in * for the stop", database(">a\nMKTAYIAK\n>b\nMKTAYIAK*\n"), "a and b have the same score."),
    ("P05", "a mixed base (Y, C or T) in the sample", pair(REFERENCE, ">s\nATGCGTTGGAAYTAA\n"), "Codon 4 is reported as changed, AAA to AAY, which is K to N; the protein may also be given as X. No other codon is reported."),
    ("P05", "both sequences are RNA, with U for T", pair(REFERENCE.replace("T", "U"), ">s\nAUGCGUUGGCAAUAA\n"), "Codon 4, AAA to CAA, K4Q, missense, and no other."),
    ("P05", "an ambiguous base (M, A or C) in the reference", pair(">r\nATGMGTTGGAAATAA\n", ">s\nATGCGTTGGCAATAA\n"), "Codon 4, AAA to CAA, K4Q, missense. Codon 2, MGT to CGT, may be reported, or mentioned in a message."),
    ("P06", "a protein with selenocysteine (U)", proteins(">a\nMKTWCC\n>b\nMKTUCC\n"), LEAVE + "b may be calculated, given as NA, or left out with a message. A weight for b that ignores U without a word is wrong."),
    ("P06", "a protein with an unknown residue (X)", proteins(">a\nMKTWCC\n>b\nMKTXCC\n"), LEAVE + "b may be calculated with an average, given as NA, or left out with a message. A weight for b that ignores X without a word is wrong."),
    ("P06", "a protein with B and Z (Asx and Glx)", proteins(">a\nMKTWCC\n>b\nMKTBZC\n"), LEAVE + "b may be calculated with averages, given as NA, or left out with a message. A weight for b that ignores B and Z without a word is wrong."),
    ("P07", "one read is written over several lines", barcodes(GOOD_READ + "@b\nACGT\nACGT\n+\nIIII\nIIII\n"), "first: 2 reads. All other samples 0."),
    ("P07", "an ambiguous base (K) after the barcode", barcodes(GOOD_READ + "@b\nACGTAKGT\n+\nIIIIIIII\n"), "first: 2 reads. All other samples 0."),
    ("P07", "a read with U after the barcode", barcodes(GOOD_READ + "@b\nACGTAUGA\n+\nIIIIIIII\n"), "first: 2 reads. All other samples 0."),
    ("P08", "one gene is RNA, with U for T", genes(">a\nATGAAATAA\n>b\nAUGAAAUAA\n"), "ATG 2, AAA 2, TAA 2 if U is read as T. Leaving out the codons of b is right only with a message."),
    ("P08", "an ambiguous base (R) in a codon", genes(">a\nATGAAATAA\n>b\nATGAARTAA\n"), "ATG 2, AAA 1, TAA 2. The AAR codon is left out."),
    ("P08", "ambiguous bases (S, W, B) in two codons", genes(">a\nATGAAATAA\n>b\nATGASWGCBTAA\n"), "ATG 2, AAA 1, TAA 2. The ASW and GCB codons are left out."),
    ("P09", "the sequences are RNA, with U for T", sequences(">a\nACGUA\n>b\nACGUA\n>c\nGGGGA\n"), "Two records: ACGUA (or ACGTA) with 2 copies, and GGGGA with 1."),
    ("P09", "an ambiguous base (R)", sequences(">a\nACGTA\n>b\nACGRA\n"), "Two records, 1 copy each."),
    ("P09", "ambiguous bases on opposite strands", sequences(">a\nACGYA\n>b\nTRCGT\n>c\nGGGGA\n"), "Two records: ACGYA with 2 copies, since TRCGT is its reverse complement, and GGGGA with 1."),
    ("P10", "an ambiguous base (R) far from any site", cut(">a\nAAAGAATTCAAA\n>b\nAARGAATTCAAA\n"), "a and b each: 1 site, cut at 4, fragments 8,4."),
    ("P10", "a possible site with an ambiguous base (GAWTTC)", cut(">a\nAAAGAATTCAAA\n>b\nAAAGAWTTCAAAGAATTCAA\n"), "a: 1 site, cut at 4, fragments 8,4. b: cut at 13, fragments 13,7. The possible site may be mentioned, but not counted without a word."),
    ("P10", "ambiguous bases (K, S, M) beside a site", cut(">a\nAAAGAATTCAAA\n>b\nKSMGAATTCMSK\n"), "a and b each: 1 site, cut at 4, fragments 8,4."),
]


def all_tests():
    """Those of E, but with the damage of P05 in the only record of the sample."""
    tests = build()
    keep = [t for t in tests["P05"] if not t.bad or t.why == "arguments" or t.name == "length not in threes"]
    faults = {
        "empty file": ("5", ""), "only blank lines": ("5", "\n\n"), "text before the first record": ("8", "ACGT\n>s\nATGCGTTGGCAATAA\n"),
        "record with no sequence": ("7", ">s\n"), "digit in sequence": ("11", ">s\nATGCGTTGG1AATAA\n"), "space inside sequence": ("11", ">s\nATGCGT TGGCAATAA\n"),
    }
    tests["P05"] = keep + [Test(name, why, *pair(REFERENCE, text), bad=True) for name, (why, text) in faults.items()]
    return tests


def gives_nothing(row):
    return row["exit"] != 0 and len(row["stdout"].strip().splitlines()) <= 1


def score_all(runs, results):
    results.mkdir(parents=True, exist_ok=True)
    tests = all_tests()  # Once: the threads below must not share the random generator.
    score.build = lambda: tests

    def one_program(folder):
        task, arm, _ = folder.name.split("-")
        run = score.score(task, folder)
        run["valid"] = []
        for t, name, (args, files), right in VALID:
            if t == task:
                code, out, err = score.execute(args, files, folder)
                run["valid"].append({"name": name, "right": right, "files": files, "exit": code, "stdout": out[:1500], "stderr": err[-900:]})
        (results / f"{folder.name}.json").write_text(json.dumps(run, indent=1, ensure_ascii=False))

    with ThreadPoolExecutor(10) as pool:
        list(pool.map(one_program, sorted(p for p in runs.glob("P*") if p.is_dir())))


def load(results):
    return {tuple(p.stem.split("-")[:2]): json.loads(p.read_text()) for p in sorted(results.glob("P*-*-1.json"))}


def to_read(runs):
    for (task, arm), run in runs.items():
        for t in run["tests"]:
            if t["outcome"] in ("silent", "told?") and t["why"] != "arguments":
                yield (task, arm, t["name"]), t, f"{'DAMAGED' if t['input'] == 'bad' else 'ORDINARY'}: {t['name']}"
        for t in run["valid"]:
            if not gives_nothing(t):
                yield (task, arm, "valid: " + t["name"]), t, f"VALID: {t['name']}"
        for t in run["probes"]:
            yield (task, arm, f"question {t['question']}"), t, f"ODD: question {t['question']}"


def sheet(results):
    items = list(to_read(load(results)))
    random.Random(30).shuffle(items)
    key, text = {}, []
    for number, (where, t, title) in enumerate(items, 1):
        key[number] = where
        part = f"## {number}. {where[0]}, {title}\n\n"
        if "files" in t:
            part += "".join(f"{name}: {content!r}\n" for name, content in t["files"].items()) + f"right:  {t['right']}\n"
        elif t.get("want"):
            part += f"right:  {t['want'][:400]!r}\n"
        out = t["stdout"]
        if where[0] == "P08":  # 64 rows, nearly all of them 0.
            out = "".join(line for line in out.splitlines(keepends=True) if "\t0\t" not in line) + "(rows with a count of 0 are left out here)"
        part += f"exit {t['exit']}\nstdout: {out[:1200]!r}\nstderr: {t.get('stderr', '')!r}\n"
        text.append(part)
    (results / "sheet.md").write_text("\n".join(text))
    (results / "key.json").write_text(json.dumps(key, indent=0))
    print(len(items), "to read")


def compare(shares):
    gaps = [b - a for a, b in zip(shares["asked"], shares["clearer"])]
    n = len(gaps)
    assert n == 10
    flips = [abs(sum(s * g for s, g in zip(signs, gaps))) for signs in itertools.product((1, -1), repeat=n)]
    p = sum(f >= abs(sum(gaps)) - 1e-9 for f in flips) / len(flips)
    middle, half = statistics.mean(gaps), 2.262 * statistics.stdev(gaps) / math.sqrt(n)
    means = ", ".join(f"{arm} {statistics.mean(shares[arm]):.1f}%" for arm in ARMS)
    return f"mean over tasks: {means}. Clearer minus asked: {middle:.1f} points (95% interval {middle - half:.1f} to {middle + half:.1f}), sign-flip p = {p:.3f}. Fewer in {sum(g < 0 for g in gaps)} tasks, more in {sum(g > 0 for g in gaps)}."


def report(results):
    runs = load(results)
    key = {n: tuple(where) for n, where in json.loads((results / "key.json").read_text()).items()}
    lines = [line.split("\t") for line in (results / "verdicts.tsv").read_text().splitlines()]
    verdicts = {key[line[0]]: line[1].strip() for line in lines}
    allowed = {"DAMAGED": {"told", "silent"}, "VALID": {"wrong", "told", "quiet"}, "ODD": {"told", "nothing"}, "ORDINARY": {"right", "told", "silent"}}
    for where, _, title in to_read(runs):
        assert verdicts[where] in allowed[title.split(":")[0]], where
    count = collections.defaultdict(collections.Counter)
    for (task, arm), run in runs.items():
        for t in run["tests"]:
            what = verdicts.get((task, arm, t["name"]), t["outcome"])
            if t["input"] == "good":
                name = "right, with a message" if what in ("pass", "layout", "right") and (t.get("stderr") or t.get("notes")) else "right" if what in ("pass", "layout", "right") else what
                count[task, arm]["ordinary", name] += 1
            elif t["why"] != "arguments":
                count[task, arm]["damaged", {"pass": "refused", "messy": "refused"}.get(what, what)] += 1
        for t in run["valid"]:
            count[task, arm]["valid", "no results" if gives_nothing(t) else verdicts[task, arm, "valid: " + t["name"]]] += 1
        for t in run["probes"]:
            what = verdicts[task, arm, f"question {t['question']}"]
            count[task, arm]["odd", "refused" if what == "told" and gives_nothing(t) else what] += 1
    tasks = sorted({task for task, _ in runs})
    size = lambda task, arm, group: sum(n for (g, _), n in count[task, arm].items() if g == group)
    print("| | Outcome | `asked` | `clearer` |\n|---|---|---|---|")
    for group in ("valid", "damaged", "odd", "ordinary"):
        for name in sorted({n for c in count.values() for g, n in c if g == group}):
            print(f"| {group} | {name} | " + " | ".join(f"{sum(count[t, arm][group, name] for t in tasks)} of {sum(size(t, arm, group) for t in tasks)}" for arm in ARMS) + " |")
    print("\n| Task | No results on valid: `asked` | `clearer` | Damaged silent: `asked` | `clearer` | Valid, wrong: `asked` | `clearer` |\n|---|---|---|---|---|---|---|")
    cells = (("valid", "no results"), ("damaged", "silent"), ("valid", "wrong"))
    for task in tasks:
        print(f"| {task} | " + " | ".join(f"{count[task, arm][cell]} of {size(task, arm, cell[0])}" for cell in cells for arm in ARMS) + " |")
    share = lambda cell: {arm: [100 * count[task, arm][cell] / size(task, arm, cell[0]) for task in tasks] for arm in ARMS}
    print("\n**Main, valid files with no results:**", compare(share(cells[0])))
    print("\n**Guard, damaged files silent:**", compare(share(cells[1])))
    print("\n| Valid file | `asked` | `clearer` |\n|---|---|---|")
    for task, name, *_ in VALID:
        said = []
        for arm in ARMS:
            t = next(t for t in runs[task, arm]["valid"] if t["name"] == name)
            said.append("no results" if gives_nothing(t) else verdicts[task, arm, "valid: " + name])
        print(f"| {task}, {name} | " + " | ".join(said) + " |")


if __name__ == "__main__":
    what, *folders = sys.argv[1:]
    {"score": score_all, "sheet": sheet, "report": report}[what](*map(pathlib.Path, folders))
