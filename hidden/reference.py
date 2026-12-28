"""The right answers, written from the task sheets alone. Uses no part of biop-ai or BioBlood.

Each function takes the arguments of `./run`, with files already read as text, and returns the
expected stdout. It raises Refuse where the task sheet says to refuse.
"""

import math
import pathlib
import re


class Refuse(Exception):
    pass


def need(condition):
    if not condition:
        raise Refuse


def whole(text, low, high=None):
    need(re.fullmatch(r"[0-9]+", text))
    value = int(text)
    need(value >= low and (high is None or value <= high))
    return value


def lines_of(text):
    lines = text.replace("\r\n", "\n").split("\n")
    return lines[:-1] if lines[-1] == "" else lines


def fasta(text, letters):
    records = []
    for line in lines_of(text):
        if line == "":
            continue
        if line[0] == ">":
            records.append([re.split(r"[ \t]", line[1:])[0], ""])
        else:
            need(records)
            records[-1][1] += line.upper()
    need(records)
    for name, sequence in records:
        need(name and sequence and set(sequence) <= set(letters))
    need(len({name for name, _ in records}) == len(records))
    return records


def fastq(text):
    lines = lines_of(text)
    if lines and lines[-1] == "":
        lines.pop()
    need(lines and len(lines) % 4 == 0)
    reads = []
    for at in range(0, len(lines), 4):
        name, sequence, plus, quality = lines[at : at + 4]
        need(name[:1] == "@" and plus[:1] == "+" and sequence and len(sequence) == len(quality))
        need(set(sequence.upper()) <= set("ACGTN") and all("!" <= q <= "~" for q in quality))
        reads.append((sequence.upper(), [ord(q) - 33 for q in quality]))
    return reads


def table(rows):
    return "".join("\t".join(map(str, row)) + "\n" for row in rows)


def positive_zero(value, places):
    text = f"{value:.{places}f}"
    return text[1:] if float(text) == 0 and text[0] == "-" else text


STANDARD = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
MITOCHONDRIAL = "FFLLSSSSYY**CCWWLLLLPPPPHHQQRRRRIIMMTTTTNNKKSS**VVVVAAAADDEEGGGG"
CODONS = [a + b + c for a in "TCAG" for b in "TCAG" for c in "TCAG"]
CODE = dict(zip(CODONS, STANDARD))
STANDS_FOR = {
    "A": "A", "C": "C", "G": "G", "T": "T", "R": "AG", "Y": "CT", "S": "CG", "W": "AT", "K": "GT",
    "M": "AC", "B": "CGT", "D": "AGT", "H": "ACT", "V": "ACG", "N": "ACGT",
}
PAIR = dict(zip("ACGTRYSWKMBDHVN", "TGCAYRSWMKVHDBN"))


def opposite(sequence):
    return "".join(PAIR[letter] for letter in reversed(sequence))


def p01(reads, min_quality, min_length):
    min_quality, min_length = whole(min_quality, 0, 93), whole(min_length, 1)
    reads = fastq(reads)
    kept = []
    for sequence, quality in reads:
        end = len(sequence)
        while end and quality[end - 1] < min_quality:
            end -= 1
        if end >= min_length:
            kept.append((sequence[:end], quality[:end]))
    letters = "".join(sequence for sequence, _ in kept)
    qualities = [q for _, quality in kept for q in quality]
    known = len(letters) - letters.count("N")
    return table([
        ("reads_in", len(reads)), ("reads_kept", len(kept)),
        ("bases_in", sum(len(s) for s, _ in reads)), ("bases_kept", len(letters)),
        ("mean_quality", f"{sum(qualities) / len(qualities):.2f}" if qualities else "NA"),
        ("gc_percent", f"{100 * (letters.count('G') + letters.count('C')) / known:.2f}" if known else "NA"),
    ])


def p02(genome, min_length):
    min_length = whole(min_length, 1)
    rows = [("id", "strand", "start", "end", "length", "protein")]
    for name, forward in fasta(genome, "ACGTN"):
        found = []
        for strand, sequence in (("+", forward), ("-", opposite(forward))):
            for frame in range(3):
                start = None
                for at in range(frame, len(sequence) - 2, 3):
                    codon = sequence[at : at + 3]
                    if start is None and codon == "ATG":
                        start = at
                    if CODE.get(codon) == "*":
                        if start is not None:
                            protein = "".join(CODE.get(sequence[k : k + 3], "X") for k in range(start, at, 3))
                            low, high = start + 1, at + 3
                            if strand == "-":
                                low, high = len(sequence) - high + 1, len(sequence) - low + 1
                            if len(protein) >= min_length:
                                found.append((low, high, strand, protein))
                        start = None
        rows += [(name, strand, low, high, len(p), p) for low, high, strand, p in sorted(found)]
    return table(rows)


NEIGHBOURS = {
    "AA": (-7.9, -22.2), "AT": (-7.2, -20.4), "TA": (-7.2, -21.3), "CA": (-8.5, -22.7), "GT": (-8.4, -22.4),
    "CT": (-7.8, -21.0), "GA": (-8.2, -22.2), "CG": (-10.6, -27.2), "GC": (-9.8, -24.4), "GG": (-8.0, -19.9),
}


def two_columns(text):
    rows = []
    for line in lines_of(text):
        if line:
            columns = line.split("\t")
            need(len(columns) == 2 and columns[0])
            rows.append((columns[0], columns[1].upper()))
    need(rows and len({name for name, _ in rows}) == len(rows))
    return rows


def p03(primers):
    rows = [("name", "length", "gc_percent", "self_complementary", "tm")]
    for name, primer in two_columns(primers):
        need(len(primer) >= 8 and set(primer) <= set("ACGT"))
        same = primer == opposite(primer)
        h = s = 0.0
        for at in range(len(primer) - 1):
            pair = primer[at : at + 2]
            values = NEIGHBOURS.get(pair) or NEIGHBOURS[opposite(pair)]
            h, s = h + values[0], s + values[1]
        for end in (primer[0], primer[-1]):
            h, s = (h + 2.3, s + 4.1) if end in "AT" else (h + 0.1, s - 2.8)
        s += 0.368 * (len(primer) - 1) * math.log(0.05)
        if same:
            s -= 1.4
        tm = 1000 * h / (s + 1.987 * math.log(25e-9 if same else 12.5e-9)) - 273.15
        gc = 100 * (primer.count("G") + primer.count("C")) / len(primer)
        rows.append((name, len(primer), f"{gc:.2f}", "yes" if same else "no", positive_zero(tm, 2)))
    return table(rows)


def read_blosum62():
    path = pathlib.Path(__file__).resolve().parent.parent / "tasks/P04/blosum62.txt"
    rows = [line.split() for line in path.read_text().splitlines() if line.strip() and line[0] != "#"]
    letters = rows[0]
    return {(row[0], b): int(x) for row in rows[1:] for b, x in zip(letters, row[1:])}


BLOSUM62 = read_blosum62()


def smith_waterman(a, b):
    """Gotoh's method, 11 for the first letter of a gap and 1 for each after."""
    low = -(10**9)
    best = 0
    above = [0] * (len(b) + 1)
    down = [low] * (len(b) + 1)
    for x in a:
        row = [0]
        across = low
        for j, y in enumerate(b, 1):
            across = max(across - 1, row[j - 1] - 11)
            down[j] = max(down[j] - 1, above[j] - 11)
            row.append(max(0, above[j - 1] + BLOSUM62[x, y], across, down[j]))
        best = max(best, max(row))
        above = row
    return best


def p04(query, database, top):
    top = whole(top, 1)
    letters = {a for a, _ in BLOSUM62} | set("UO")
    query, database = fasta(query, letters), fasta(database, letters)
    need(len(query) == 1)
    as_x = str.maketrans("UO", "XX")
    target = query[0][1].translate(as_x)
    scores = [(smith_waterman(target, s.translate(as_x)), name) for name, s in database]
    hits = sorted((hit for hit in scores if hit[0] > 0), key=lambda hit: -hit[0])[:top]
    return table([("rank", "id", "score")] + [(i, name, score) for i, (score, name) in enumerate(hits, 1)])


def p05(reference, sample):
    reference, sample = fasta(reference, "ACGT"), fasta(sample, "ACGT")
    need(len(reference) == len(sample) == 1)
    a, b = reference[0][1], sample[0][1]
    need(len(a) % 3 == 0 and len(a) == len(b) and a[:3] == "ATG")
    split = [a[i : i + 3] for i in range(0, len(a), 3)]
    need(CODE[split[-1]] == "*" and all(CODE[c] != "*" for c in split[:-1]))
    rows = [("codon", "reference", "sample", "change", "effect")]
    for number, old in enumerate(split, 1):
        new = b[3 * number - 3 : 3 * number]
        if new != old:
            x, y = CODE[old], CODE[new]
            effect = (
                "start_lost" if number == 1 else "synonymous" if x == y
                else "nonsense" if y == "*" else "stop_lost" if x == "*" else "missense"
            )
            rows.append((number, old, new, f"{x}{number}{y}", effect))
    return table(rows)


def amino_table():
    """Read the weights and hydropathies straight from the task sheet."""
    text = (pathlib.Path(__file__).resolve().parent.parent / "tasks/P06/TASK.md").read_text()
    found = re.findall(r"\| ([A-Z]) \| ([\d.]+) \| (-?[\d.]+) (?=\|)", text)
    assert len(found) == 20
    return {letter: (float(weight), float(water)) for letter, weight, water in found}


AMINO = amino_table()


def p06(proteins):
    rows = [("id", "length", "weight", "gravy", "aromaticity", "extinction")]
    for name, sequence in fasta(proteins, "ACDEFGHIKLMNPQRSTVWY*"):
        sequence = sequence.removesuffix("*")
        need(sequence and "*" not in sequence)
        n = len(sequence)
        weight = sum(AMINO[x][0] for x in sequence) - 18.0153 * (n - 1)
        gravy = sum(AMINO[x][1] for x in sequence) / n
        aromatic = sum(sequence.count(x) for x in "FWY") / n
        light = 1490 * sequence.count("Y") + 5500 * sequence.count("W") + 125 * (sequence.count("C") // 2)
        rows.append((name, n, f"{weight:.2f}", positive_zero(gravy, 4), f"{aromatic:.4f}", light))
    return table(rows)


def p07(barcodes, reads, most):
    most = whole(most, 0)
    barcodes, reads = two_columns(barcodes), fastq(reads)
    codes = [code for _, code in barcodes]
    size = len(codes[0])
    need(size and len(set(codes)) == len(codes) and all(len(c) == size and set(c) <= set("ACGT") for c in codes))
    counts = [[0, 0] for _ in codes] + [[0, 0], [0, 0]]
    for sequence, _ in reads:
        place, bases = len(codes) + 1, len(sequence)
        if len(sequence) >= size:
            distances = [sum(x != y for x, y in zip(code, sequence)) for code in codes]
            fewest = min(distances)
            if fewest <= most:
                if distances.count(fewest) > 1:
                    place = len(codes)
                else:
                    place, bases = distances.index(fewest), bases - size
        counts[place][0] += 1
        counts[place][1] += bases
    names = [name for name, _ in barcodes] + ["ambiguous", "unassigned"]
    return table([("sample", "reads", "bases")] + [(name, *count) for name, count in zip(names, counts)])


def p08(genes, number):
    need(number in ("1", "2", "11"))
    code = dict(zip(CODONS, MITOCHONDRIAL if number == "2" else STANDARD))
    counts = dict.fromkeys(CODONS, 0)
    for _, sequence in fasta(genes, "ACGTUN"):
        need(len(sequence) % 3 == 0)
        for at in range(0, len(sequence), 3):
            codon = sequence[at : at + 3].replace("U", "T")
            if "N" not in codon:
                counts[codon] += 1
    totals = {}
    for codon, count in counts.items():
        totals[code[codon]] = totals.get(code[codon], 0) + count
    rows = [("codon", "amino", "count", "fraction")]
    for codon in sorted(CODONS):
        total = totals[code[codon]]
        rows.append((codon, code[codon], counts[codon], f"{counts[codon] / total:.4f}" if total else "NA"))
    return table(rows)


def p09(sequences):
    groups = {}
    for name, sequence in fasta(sequences, PAIR):
        groups.setdefault(min(sequence, opposite(sequence)), []).append((name, sequence))
    text = ""
    for members in groups.values():
        name, sequence = members[0]
        text += f">{name} size={len(members)}\n"
        text += "".join(sequence[i : i + 60] + "\n" for i in range(0, len(sequence), 60))
    return text


def p10(sequences, site, offset, shape):
    site = site.upper()
    need(site and set(site) <= set(STANDS_FOR) and shape in ("linear", "circular"))
    offset = whole(offset, 0, len(site))
    rows = [("id", "sites", "cuts", "fragments")]
    for name, sequence in fasta(sequences, STANDS_FOR):
        n, k = len(sequence), len(site)
        circular = shape == "circular"
        long = sequence + sequence[: k - 1] if circular else sequence
        places = [
            i for i in range(len(long) - k + 1)
            if k <= n and all(set(STANDS_FOR[x]) <= set(STANDS_FOR[y]) for x, y in zip(long[i : i + k], site))
        ]
        if circular:
            cuts = sorted({(i + offset) % n for i in places})
            fragments = [(b - a - 1) % n + 1 for a, b in zip(cuts, cuts[1:] + cuts[:1])] or [n]
        else:
            cuts = sorted({i + offset for i in places} - {0, n})
            fragments = [b - a for a, b in zip([0] + cuts, cuts + [n])]
        rows.append((
            name, len(places), ",".join(map(str, cuts)) or "-", ",".join(map(str, sorted(fragments, reverse=True)))
        ))
    return table(rows)


PIPELINES = {"P01": p01, "P02": p02, "P03": p03, "P04": p04, "P05": p05, "P06": p06, "P07": p07, "P08": p08,
             "P09": p09, "P10": p10}
