"""Time BioBlood against biop-ai and parasail, and write the results as JSON.

    cabi/build.sh python
    blood build timings.main -o build/timings
    uv run --no-project --with-editable $BIOP_AI --with parasail python bench/compare.py SPROT.fasta

SPROT.fasta is Swiss-Prot, unpacked, from https://www.uniprot.org/help/downloads. Takes a minute
or two. Every time is the best of several, and both sides must give the same answers.
"""

import json
import os
import pathlib
import platform
import random
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cabi"))

import bioblood
import parasail

from Bio import Align, SeqIO
from Bio.Align import substitution_matrices
from Bio.Seq import reverse_complement, translate
from Bio.SeqUtils import MeltingTemp, gc_fraction
from Bio.SeqUtils.CheckSum import crc64

BLOSUM62 = substitution_matrices.load("BLOSUM62")
QUERIES = {"HBA_HUMAN": 142, "P53_HUMAN": 393, "EGFR_HUMAN": 1210}


def best_time(work, rounds=5):
    """Return the shortest time in seconds, and the answer."""
    times = []
    for _ in range(rounds):
        start = time.perf_counter()
        answer = work()
        times.append(time.perf_counter() - start)
    return min(times), answer


def everyday(folder, proteins):
    """The same work as programs/timings, in each language."""
    dna = "".join(random.choices("ACGT", k=3_000_000))
    (folder / "dna.txt").write_text(dna)
    fasta = "".join(f">{r.description}\n{r.seq}\n" for r in proteins)
    (folder / "proteins.fasta").write_text(fasta)
    files = [str(folder / "dna.txt"), str(folder / "proteins.fasta")]
    output = subprocess.run([ROOT / "build/timings", *files], check=True, capture_output=True, text=True).stdout
    blood = {name: (int(ns) / 1e9, int(answer)) for name, ns, answer in map(str.split, output.splitlines())}

    primer = dna[:25]
    work = {
        "reverse_complement": lambda: len(reverse_complement(dna)),
        "gc_fraction": lambda: int(gc_fraction(dna) * 1e9),
        "crc64": lambda: len(crc64(dna)),
        "translate": lambda: len(translate(dna)),
        "parse_fasta": lambda: len(list(SeqIO.parse(files[1], "fasta"))),
        "tm_nn_1000": lambda: int(sum(MeltingTemp.Tm_NN(primer) for _ in range(1000))),
    }
    rows = []
    for name, function in work.items():
        seconds, answer = best_time(function, 3)
        assert answer == blood[name][1], (name, answer, blood[name])
        rows.append({"what": name, "python_s": seconds, "blood_s": blood[name][0]})
    return rows


def pairwise():
    """One pair of 2,000-letter proteins, on one core. Both are called from Python."""
    a, b = ("".join(random.choices("ARNDCQEGHILKMFPSTWYV", k=2000)) for _ in range(2))
    rows = []
    for mode in ("global", "local"):
        for gaps, opened, extended in (("open and extend", -11.0, -1.0), ("simple", -2.0, -2.0)):
            aligner = Align.PairwiseAligner(
                mode=mode, substitution_matrix=BLOSUM62, open_gap_score=opened, extend_gap_score=extended
            )
            options = {"local": mode == "local", "blosum62": True, "open": opened, "extend": extended}
            for what, theirs, ours in (
                ("score", lambda: aligner.score(a, b), lambda: bioblood.score(a, b, **options)),
                ("alignment", lambda: str(aligner.align(a, b)[0]), lambda: bioblood.align(a, b, **options)),
            ):
                python_s, want = best_time(theirs, 9)
                blood_s, got = best_time(ours, 9)
                assert want == got or abs(want - got) < 1e-6
                rows.append({"what": what, "mode": mode, "gaps": gaps, "python_s": python_s, "blood_s": blood_s})
    return rows


def search_once(threads, folder, query):
    """Time a search in a new process, since the number of threads is fixed when one starts."""
    code = (
        "import sys, json, time; sys.path.insert(0, sys.argv[1]); import bioblood\n"
        "query, *targets = open(sys.argv[2]).read().split()\n"
        "times = []\n"
        "for _ in range(4):\n"
        "    start = time.perf_counter(); scores = bioblood.search(query, targets)\n"
        "    times.append(time.perf_counter() - start)\n"
        "print(json.dumps([min(times), scores]))"
    )
    path = folder / "search.txt"
    path.write_text("\n".join(query))
    environment = {**os.environ, "BLOOD_THREADS": str(threads)}
    command = [sys.executable, "-c", code, str(ROOT / "cabi"), str(path)]
    output = subprocess.run(command, check=True, capture_output=True, text=True, env=environment).stdout
    return json.loads(output)


def search(folder, records):
    """Three queries against a sample of Swiss-Prot. The C loop gets a smaller sample."""
    find = {name: next(str(r.seq) for r in records if r.id.endswith(f"|{name}")) for name in QUERIES}
    usable = [str(r.seq) for r in records if not set(str(r.seq)) & set("UO")]
    sample = random.sample(usable, 20_000)
    small = sample[:300]
    letters, small_letters = sum(map(len, sample)), sum(map(len, small))
    aligner = Align.PairwiseAligner(
        mode="local", substitution_matrix=BLOSUM62, open_gap_score=-11, extend_gap_score=-1
    )
    rows, threads = [], []
    for name, query in find.items():
        python_s, want = best_time(lambda: [aligner.score(target, query) for target in small], 3)
        profile = parasail.profile_create_sat(query, parasail.blosum62)
        parasail_s, theirs = best_time(
            lambda: [parasail.sw_striped_profile_sat(profile, t, 11, 1).score for t in sample], 3
        )
        blood_s, ours = search_once(1, folder, [query, *sample])
        assert ours == theirs and ours[: len(small)] == want
        rows.append({
            "query": name, "letters": len(query),
            "python_gcups": len(query) * small_letters / python_s / 1e9,
            "parasail_gcups": len(query) * letters / parasail_s / 1e9,
            "blood_gcups": len(query) * letters / blood_s / 1e9,
        })
    query = find["EGFR_HUMAN"]
    for count in (1, 2, 4, 8, 16, 32, 56):
        if count <= (os.cpu_count() or 1):
            seconds, _ = search_once(count, folder, [query, *sample])
            threads.append({"threads": count, "gcups": len(query) * letters / seconds / 1e9})
    return rows, threads


def main():
    random.seed(494)
    records = list(SeqIO.parse(sys.argv[1], "fasta"))
    with tempfile.TemporaryDirectory() as name:
        folder = pathlib.Path(name)
        by_query, by_threads = search(folder, records)
        results = {
            "python": platform.python_version(),
            "cpu": next(
                (line.split(":")[1].strip() for line in open("/proc/cpuinfo") if line.startswith("model name")), ""
            ),
            "everyday": everyday(folder, records[:50_000]),
            "pairwise": pairwise(),
            "search": by_query,
            "threads": by_threads,
        }
    json.dump(results, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main()
