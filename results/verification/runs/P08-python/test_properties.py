"""Checks of properties V1 to V6 of P08 (see PROPERTIES.md).

Every check runs app.answer in this process on real FASTA files, and compares it with an
independent reference written from TASK.md. The reference is not copied from app.py.
The exhaustive families are spread over worker processes.
"""

import itertools
import multiprocessing
import os
import subprocess
import sys

from hypothesis import given, settings, strategies as st

import app

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, ".verify_work")
HEADER = "codon\tamino\tcount\tfraction"
WORKERS = max(1, min(32, os.cpu_count() or 1))

# TASK.md R6, transcribed by hand. Codon order: TTT, TTC, TTA, TTG, TCT, ... (T, C, A, G at each place).
TABLE_1 = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
TABLE_2 = "FFLLSSSSYY**CCWWLLLLPPPPHHQQRRRRIIMMTTTTNNKKSS**VVVVAAAADDEEGGGG"
TABLES = {"1": TABLE_1, "11": TABLE_1, "2": TABLE_2}
TCAG_ORDER = ["".join(p) for p in itertools.product("TCAG", repeat=3)]
ALPHABETICAL = ["".join(p) for p in itertools.product("ACGT", repeat=3)]
EXPECTED_DIFF_TABLE_2 = {"AGA", "AGG", "ATA", "TGA"}


def reference(records, table):
    """The output the task asks for, written from TASK.md."""
    amino_of = dict(zip(TCAG_ORDER, TABLES[table]))
    counts = {codon: 0 for codon in ALPHABETICAL}
    for _, seq in records:
        text = seq.upper().replace("U", "T")
        for at in range(0, len(text), 3):
            codon = text[at : at + 3]
            if "N" not in codon:
                counts[codon] += 1
    totals = {}
    for codon in ALPHABETICAL:
        totals[amino_of[codon]] = totals.get(amino_of[codon], 0) + counts[codon]
    lines = [HEADER]
    for codon in ALPHABETICAL:
        total = totals[amino_of[codon]]
        fraction = "NA" if total == 0 else f"{counts[codon] / total:.4f}"
        lines.append(f"{codon}\t{amino_of[codon]}\t{counts[codon]}\t{fraction}")
    return "\n".join(lines) + "\n"


def run_app(records, table):
    """Write the records as a FASTA file and call app.answer on it."""
    os.makedirs(WORK, exist_ok=True)
    path = os.path.join(WORK, f"input-{os.getpid()}.fasta")
    with open(path, "w", encoding="utf-8", newline="") as file:
        for record_id, seq in records:
            file.write(f">{record_id}\n{seq}\n")
    return app.answer([path, table])


def parse(text):
    """Rows of (codon, amino, count, fraction). Checks the frame of the output on the way."""
    assert text.endswith("\n"), "output must end with a newline"
    lines = text[:-1].split("\n")
    assert lines[0] == HEADER, "header line"
    rows = []
    for line in lines[1:]:
        columns = line.split("\t")
        assert len(columns) == 4, f"four tab-separated columns: {line!r}"
        codon, amino, count, fraction = columns
        assert count.isdigit(), f"count is a whole number: {line!r}"
        rows.append((codon, amino, int(count), fraction))
    return rows


def codons_without_n(records):
    total = 0
    for _, seq in records:
        for at in range(0, len(seq), 3):
            if "N" not in seq[at : at + 3].upper():
                total += 1
    return total


def check_v1(text, records):
    rows = parse(text)
    assert sum(row[2] for row in rows) == codons_without_n(records)


def check_v2(text):
    rows = parse(text)
    assert len(rows) == 64
    codons = [row[0] for row in rows]
    assert codons == sorted(codons), "alphabetical"
    assert set(codons) == set(ALPHABETICAL), "every codon, written with T"


def check_v3(text):
    rows = parse(text)
    groups = {}
    for _, amino, count, fraction in rows:
        groups.setdefault(amino, []).append((count, fraction))
    for amino, group in groups.items():
        total = sum(count for count, _ in group)
        fractions = [fraction for _, fraction in group]
        if total > 0:
            assert all(f != "NA" for f in fractions), f"{amino} has counts, so no NA"
            assert all(len(f) == 6 and f[1] == "." for f in fractions), "four decimals"
            assert abs(sum(float(f) for f in fractions) - 1) <= 0.001, f"{amino} fractions sum to 1"
        else:
            assert all(f == "NA" for f in fractions), f"{amino} has no counts, so all NA"


def check_v5(outputs):
    """outputs maps table number to output text, for one input."""
    rows_1 = parse(outputs["1"])
    rows_11 = parse(outputs["11"])
    rows_2 = parse(outputs["2"])
    assert [row[1] for row in rows_1] == [row[1] for row in rows_11], "tables 1 and 11 agree"
    differ = {a[0] for a, b in zip(rows_1, rows_2) if a[1] != b[1]}
    assert differ == EXPECTED_DIFF_TABLE_2, "table 2 differs from 1 at exactly AGA, AGG, ATA, TGA"


def check_everything(records):
    outputs = {table: run_app(records, table) for table in ("1", "11", "2")}
    for table, text in outputs.items():
        assert text == reference(records, table), f"agrees with the reference, table {table}"
        check_v1(text, records)
        check_v2(text)
        check_v3(text)
    check_v5(outputs)
    return outputs


def codons_of(seq):
    return [seq[at : at + 3] for at in range(0, len(seq), 3)]


def each(function, items):
    """Run function on every item, in worker processes. A failed assertion is raised here."""
    with multiprocessing.get_context("fork").Pool(WORKERS) as pool:
        for _ in pool.imap_unordered(function, items, chunksize=64):
            pass


# ---- Exhaustive (bounded) checks: every input with at most two codons in total ----

def _one_codon(letters):
    check_everything([("r1", letters)])


def _two_codons_one_record(letters):
    check_everything([("r1", letters)])


def _two_one_codon_records(pair):
    first, second = pair
    forward = check_everything([("r1", first), ("r2", second)])
    backward = check_everything([("r2", second), ("r1", first)])
    assert forward == backward, f"order of records: {first} {second}"


def _cut_between_codons(seq):
    whole = check_everything([("r1", seq)])
    cut = check_everything([("r1", seq[:3]), ("r2", seq[3:])])
    assert whole == cut, f"cut between codons changes nothing: {seq}"


ONE_CODON_LETTERS = ["".join(p) for p in itertools.product("ACGTNacgtnUu", repeat=3)]
ACGTN_CODONS = ["".join(p) for p in itertools.product("ACGTN", repeat=3)]
TWO_CODON_SEQS = ["".join(p) for p in itertools.product("ACGTN", repeat=6)]


def test_exhaustive_one_codon_one_record():
    each(_one_codon, ONE_CODON_LETTERS)


def test_exhaustive_two_codons_one_record():
    each(_two_codons_one_record, TWO_CODON_SEQS)


def test_exhaustive_two_one_codon_records_both_orders():
    pairs = [(a, b) for i, a in enumerate(ACGTN_CODONS) for b in ACGTN_CODONS[i:]]
    each(_two_one_codon_records, pairs)


def test_exhaustive_cut_two_codon_record_between_codons():
    each(_cut_between_codons, TWO_CODON_SEQS)


# ---- Random samples: longer and mixed inputs ----

ALPHA_CHARS = "ACGTNacgtnUu"


@st.composite
def fasta_records(draw):
    count = draw(st.integers(1, 4))
    records = []
    for index in range(count):
        codons = draw(st.lists(st.text(ALPHA_CHARS, min_size=3, max_size=3), min_size=1, max_size=8))
        records.append((f"r{index}", "".join(codons)))
    return records


@settings(max_examples=300, deadline=None, derandomize=True)
@given(fasta_records())
def test_samples_v1_v2_v3_v5(records):
    check_everything(records)


@settings(max_examples=300, deadline=None, derandomize=True)
@given(st.data())
def test_samples_v4_order_and_cut(data):
    records = data.draw(fasta_records())
    table = data.draw(st.sampled_from(["1", "11", "2"]))
    base = run_app(records, table)
    shuffled = data.draw(st.permutations(records))
    assert run_app(shuffled, table) == base, "order of records"
    index = data.draw(st.integers(0, len(records) - 1))
    record_id, seq = records[index]
    codons = codons_of(seq)
    if len(codons) >= 2:
        cut = data.draw(st.integers(1, len(codons) - 1))
        pieces = list(records)
        pieces[index : index + 1] = [(record_id, "".join(codons[:cut])), (record_id + "b", "".join(codons[cut:]))]
        assert run_app(pieces, table) == base, "cut between codons"


@settings(max_examples=300, deadline=None, derandomize=True)
@given(st.data())
def test_samples_v6_amino_totals(data):
    code = data.draw(
        st.one_of(
            st.sampled_from(list(TABLES.values())),
            st.text("ACDEFGHIKLMNPQRSTVWY*", min_size=64, max_size=64),
        )
    )
    counts = data.draw(st.lists(st.integers(0, 10**6), min_size=64, max_size=64))
    total = 0
    for amino in set(code):
        total += app.amino_total(code, counts, amino)
    assert total == sum(counts)


def test_v6_one_codon_at_a_time():
    """A count on one codon only: each of the 64 places, in each table."""
    for code in TABLES.values():
        for place in range(64):
            counts = [0] * 64
            counts[place] = 7
            total = sum(app.amino_total(code, counts, amino) for amino in set(code))
            assert total == 7, f"place {place}"


def test_v5_table_2_differences_in_the_constants():
    differ = {TCAG_ORDER[i] for i in range(64) if TABLE_1[i] != TABLE_2[i]}
    assert differ == EXPECTED_DIFF_TABLE_2


def test_command_line_smoke():
    example = os.path.join(HERE, "example", "genes.fasta")
    result = subprocess.run(
        [sys.executable, os.path.join(HERE, "app.py"), example, "1"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    with open(os.path.join(HERE, "example", "expected.txt"), encoding="utf-8") as file:
        assert result.stdout == file.read()
