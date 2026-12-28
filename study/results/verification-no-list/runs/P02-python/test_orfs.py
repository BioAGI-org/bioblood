"""Checks for app.py. Run by ./verify through pytest."""

import itertools
import pathlib
import subprocess
import sys
import tempfile

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import app
import common

HERE = pathlib.Path(__file__).resolve().parent
PY = sys.executable
APP = str(HERE / "app.py")
HEADER = "id\tstrand\tstart\tend\tlength\tprotein\n"

# The standard genetic code, written out codon by codon (independent of common.py).
CODE = {}
_pairs = (
    "TTT F TTC F TTA L TTG L TCT S TCC S TCA S TCG S TAT Y TAC Y TAA * TAG * "
    "TGT C TGC C TGA * TGG W CTT L CTC L CTA L CTG L CCT P CCC P CCA P CCG P "
    "CAT H CAC H CAA Q CAG Q CGT R CGC R CGA R CGG R ATT I ATC I ATA I ATG M "
    "ACT T ACC T ACA T ACG T AAT N AAC N AAA K AAG K AGT S AGC S AGA R AGG R "
    "GTT V GTC V GTA V GTG V GCT A GCC A GCA A GCG A GAT D GAC D GAA E GAG E "
    "GGT G GGC G GGA G GGG G"
).split()
for _codon, _amino in zip(_pairs[0::2], _pairs[1::2]):
    CODE[_codon] = _amino
assert len(CODE) == 64

STOPS = {"TAA", "TAG", "TGA"}
COMPLEMENT = str.maketrans("ACGTN", "TGCAN")


def ref_rc(seq: str) -> str:
    return seq.translate(COMPLEMENT)[::-1]


def ref_protein(codons: list[str]) -> str:
    return "".join("X" if "N" in codon else CODE[codon] for codon in codons)


def ref_orfs(seq: str) -> list[tuple[str, int, int, str]]:
    """Every ORF as (strand, start, end, protein), positions counted on the forward sequence from 1."""
    size = len(seq)
    found = []
    for strand, text in (("+", seq), ("-", ref_rc(seq))):
        for frame in range(3):
            begin = None
            for pos in range(frame, size - 2, 3):
                codon = text[pos : pos + 3]
                if codon in STOPS:
                    if begin is not None:
                        protein = ref_protein([text[p : p + 3] for p in range(begin, pos, 3)])
                        text_start, text_end = begin + 1, pos + 3
                        if strand == "+":
                            found.append((strand, text_start, text_end, protein))
                        else:
                            found.append((strand, size - text_end + 1, size - text_start + 1, protein))
                        begin = None
                elif begin is None and codon == "ATG":
                    begin = pos
    return found


def ref_answer(records: list[tuple[str, str]], min_length: int) -> str:
    text = HEADER
    for rid, seq in records:
        hits = ref_orfs(seq.upper())
        hits.sort(key=lambda hit: (hit[1], hit[2], 0 if hit[0] == "+" else 1))
        for strand, start, end, protein in hits:
            if len(protein) >= min_length:
                text += f"{rid}\t{strand}\t{start}\t{end}\t{len(protein)}\t{protein}\n"
    return text


def write_fasta(path: pathlib.Path, records: list[tuple[str, str]], eol: str = "\n") -> None:
    with open(path, "w", encoding="utf-8", newline="") as file:
        for rid, seq in records:
            file.write(f">{rid}{eol}{seq}{eol}")


def run_cli(cwd: pathlib.Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([PY, APP, *args], cwd=cwd, capture_output=True, text=True, timeout=20)


# ---------- C1: the example in the task ----------

def test_example_output_exact(tmp_path: pathlib.Path) -> None:
    example = HERE / "example"
    result = subprocess.run(
        [PY, APP, "genome.fasta", "3"], cwd=example, capture_output=True, text=True, timeout=20
    )
    assert result.returncode == 0
    assert result.stderr == ""
    assert result.stdout == (example / "expected.txt").read_text(encoding="utf-8")


# ---------- C2: genetic code and reverse complement, every input of the size ----------

def test_every_codon_translates(tmp_path: pathlib.Path) -> None:
    for codon in itertools.product("ACGTN", repeat=3):
        text = "".join(codon)
        expected = "X" if "N" in text else CODE[text]
        assert common.translate_codon(text) == expected, text


def test_reverse_complement_every_short_sequence() -> None:
    for size in range(0, 7):
        for letters in itertools.product("ACGTN", repeat=size):
            seq = "".join(letters)
            assert common.reverse_complement(seq) == ref_rc(seq), seq


# ---------- C3: ORF finding, every single record built from a small codon set ----------

def test_every_short_single_record(tmp_path: pathlib.Path) -> None:
    records = []
    for size in range(1, 7):
        for letters in itertools.product("ACGTN", repeat=size):
            records.append((f"r{len(records)}", "".join(letters)))
    path = tmp_path / "all.fasta"
    write_fasta(path, records)
    for min_length in (1, 2):
        assert app.answer([str(path), str(min_length)]) == ref_answer(records, min_length)


def test_codon_arrangements_with_frame_shifts(tmp_path: pathlib.Path) -> None:
    # Start, stop, reverse-strand start and stop, N codons, and a codon that is neither.
    alphabet = ["ATG", "TAA", "TAG", "TGA", "CAT", "TTA", "NNG", "GCC"]
    records = []
    for count in range(1, 5):
        for codons in itertools.product(alphabet, repeat=count):
            for prefix in ("", "G", "GA"):
                for suffix in ("", "T"):
                    records.append((f"c{len(records)}", prefix + "".join(codons) + suffix))
    path = tmp_path / "codons.fasta"
    write_fasta(path, records)
    for min_length in (1, 2, 3):
        assert app.answer([str(path), str(min_length)]) == ref_answer(records, min_length)


# ---------- C4: MIN_LENGTH, every short text ----------

def test_min_length_every_short_text(tmp_path: pathlib.Path) -> None:
    path = tmp_path / "one.fasta"
    write_fasta(path, [("a", "ATGAAATAA")])
    alphabet = "0123456789+- .eEx"
    texts = [""] + ["".join(p) for size in (1, 2) for p in itertools.product(alphabet, repeat=size)]
    for text in texts:
        should_accept = all(letter in "0123456789" for letter in text) and text != "" and int(text) >= 1
        if should_accept:
            expected = HEADER + ("a\t+\t1\t9\t2\tMK\n" if int(text) <= 2 else "")
            assert app.answer([str(path), text]) == expected
        else:
            with pytest.raises(common.Refuse):
                app.answer([str(path), text])


# ---------- C5: the refusals of the file, one kind of problem each ----------

REFUSED_FILES = {
    "no records": b"",
    "blank lines only": b"\n\n",
    "text before first record": b"ACGT\n>a\nACGT\n",
    "empty id": b">\nACGT\n",
    "empty id with a space": b"> desc\nACGT\n",
    "empty sequence": b">a\n>b\nACGT\n",
    "repeated id": b">a\nACGT\n>a\nTTTT\n",
    "repeated id with a description": b">a x\nACGT\n>a y\nTTTT\n",
    "letter U": b">a\nACGU\n",
    "a dash": b">a\nAC-GT\n",
    "a space inside": b">a\nAC GT\n",
    "a star": b">a\nACG*\n",
    "not UTF-8": b">a\nAC\xffGT\n",
}


@pytest.mark.parametrize("name", sorted(REFUSED_FILES))
def test_refused_file(tmp_path: pathlib.Path, name: str) -> None:
    path = tmp_path / "bad.fasta"
    path.write_bytes(REFUSED_FILES[name])
    with pytest.raises((common.Refuse, UnicodeDecodeError)):
        app.answer([str(path), "1"])
    result = run_cli(tmp_path, str(path), "1")
    assert result.returncode != 0
    assert result.stdout == ""
    assert result.stderr.strip() != ""
    assert "Traceback" not in result.stderr


def test_refused_every_one_character_letter(tmp_path: pathlib.Path) -> None:
    """Each byte in the sequence line, alone: accepted only for A, C, G, T, N in either case."""
    path = tmp_path / "letter.fasta"
    for code in range(256):
        if code == 0x0A:
            continue  # a line break splits the line; not a letter test
        raw = b">a\nAC" + bytes([code]) + b"GT\n"
        path.write_bytes(raw)
        letter = bytes([code]).decode("latin-1")
        accepted = letter.upper() in "ACGTN" and code < 128
        if accepted:
            assert app.answer([str(path), "1"]).startswith(HEADER), code
        else:
            with pytest.raises((common.Refuse, UnicodeDecodeError)):
                app.answer([str(path), "1"])


def test_refused_missing_file_and_argument_count(tmp_path: pathlib.Path) -> None:
    for args in ([], ["x.fasta"], ["x.fasta", "3", "extra"]):
        result = run_cli(tmp_path, *args)
        assert result.returncode != 0 and result.stdout == "" and "Traceback" not in result.stderr
    result = run_cli(tmp_path, str(tmp_path / "missing.fasta"), "3")
    assert result.returncode != 0 and result.stdout == "" and "Traceback" not in result.stderr


# ---------- C6: valid inputs with varied line endings and case ----------

def test_valid_variants_match_reference(tmp_path: pathlib.Path) -> None:
    records = [("zeta", "atgaaatagccATGtaa"), ("alpha", "ATGNNNTAA"), ("mid", "ccatgtgatgg")]
    for eol in ("\n", "\r\n"):
        path = tmp_path / "v.fasta"
        write_fasta(path, records, eol)
        text = path.read_bytes()
        path.write_bytes(text[:-len(eol)])  # no final line ending
        assert app.answer([str(path), "1"]) == ref_answer(records, 1)
    path = tmp_path / "blank.fasta"
    path.write_text(
        ">zeta desc\natgaaatagcc\n\nATGtaa\n\n>alpha\tx\nATGNNNTAA\n>mid\nccatgtgatgg\n", encoding="utf-8"
    )
    assert app.answer([str(path), "1"]) == ref_answer(records, 1)


def test_header_only_when_nothing_found(tmp_path: pathlib.Path) -> None:
    path = tmp_path / "none.fasta"
    write_fasta(path, [("a", "CCCGGG"), ("b", "ATGAAA")])
    assert app.answer([str(path), "1"]) == HEADER
    result = run_cli(tmp_path, str(path), "1")
    assert result.returncode == 0 and result.stdout == HEADER and result.stderr == ""


# ---------- C7: random longer records and random lengths ----------

SEQUENCE = st.text(alphabet="ACGTNacgtn", min_size=1, max_size=150)


@settings(max_examples=300, deadline=None, database=None)
@given(st.lists(SEQUENCE, min_size=1, max_size=5), st.integers(1, 12), st.booleans())
def test_random_records_match_reference(seqs: list[str], min_length: int, crlf: bool) -> None:
    records = [(f"id{i}", seq) for i, seq in enumerate(seqs)]
    eol = "\r\n" if crlf else "\n"
    with tempfile.TemporaryDirectory() as folder:
        path = pathlib.Path(folder) / "random.fasta"
        write_fasta(path, records, eol)
        got = app.answer([str(path), str(min_length)])
    assert got == ref_answer(records, min_length)
