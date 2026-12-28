"""The program as a command: output, exit codes, and refusals, checked by running app.py."""

import pathlib
from collections.abc import Callable
import random
import subprocess
import tempfile

import test_core

HERE = pathlib.Path(__file__).resolve().parent
PYTHON = HERE / "python"
EXAMPLE = HERE / "example" / "sequences.fasta"
EXPECTED = (HERE / "example" / "expected.txt").read_text(encoding="utf-8")


def run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(PYTHON), "app.py", *args],
        cwd=HERE,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )


def with_file(content: bytes, body: Callable[[pathlib.Path], None]) -> None:
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".check-") as directory:
        path = pathlib.Path(directory) / "input.fasta"
        path.write_bytes(content)
        body(path)


def assert_refused(args: list[str]) -> None:
    done = run(args)
    assert done.returncode != 0, args
    assert done.stdout == "", (args, done.stdout)
    assert done.stderr.strip() != "", args
    assert "Traceback" not in done.stderr, (args, done.stderr)


def test_example_output_and_exit_code() -> None:
    done = run([str(EXAMPLE), "GAATTC", "1", "linear"])
    assert done.returncode == 0
    assert done.stdout == EXPECTED
    assert done.stderr == ""


def test_line_endings_lower_case_and_blank_lines_do_not_change_the_output() -> None:
    variants = [
        b">p1\r\nAAAGAATTCCCCCGAATTCTT\r\n>p2\r\nACGT",
        b"\n>p1\nAAAGAATTCCCCCGAATTCTT\n\n>p2\nacgt\n\n",
        b">p1 a description\nAAAGAATTCCCCCGAATTCTT\n>p2\tx\nACGT\n",
    ]
    for content in variants:
        with_file(content, lambda path: _assert_example(path))


def _assert_example(path: pathlib.Path) -> None:
    done = run([str(path), "gaattc", "1", "linear"])
    assert done.returncode == 0, done.stderr
    assert done.stdout == EXPECTED, done.stdout


def test_random_files_match_the_reference_end_to_end() -> None:
    rng = random.Random(20261228)
    for _ in range(40):
        records = []
        for number in range(rng.randint(1, 3)):
            seq = "".join(rng.choice(test_core.CODES) for _ in range(rng.randint(1, 15)))
            records.append((f"r{number}", seq))
        site = "".join(rng.choice(test_core.CODES) for _ in range(rng.randint(1, 4)))
        offset = rng.randint(0, len(site))
        shape = rng.choice(["linear", "circular"])
        content = "".join(f">{name}\n{seq}\n" for name, seq in records).encode()
        expected = "id\tsites\tcuts\tfragments\n"
        for name, seq in records:
            sites, cuts, fragments = test_core.reference(seq, site, offset, shape == "circular")
            shown = "-" if not cuts else ",".join(str(c) for c in cuts)
            lengths = ",".join(str(x) for x in fragments)
            expected += f"{name}\t{len(sites)}\t{shown}\t{lengths}\n"

        def body(path: pathlib.Path) -> None:
            done = run([str(path), site, str(offset), shape])
            assert done.returncode == 0, (content, site, offset, shape, done.stderr)
            assert done.stdout == expected, (content, site, offset, shape, done.stdout, expected)

        with_file(content, body)


def test_wrong_number_of_arguments_is_refused() -> None:
    assert_refused([])
    assert_refused([str(EXAMPLE), "GAATTC", "1"])
    assert_refused([str(EXAMPLE), "GAATTC", "1", "linear", "extra"])


def test_missing_file_is_refused() -> None:
    assert_refused(["/nonexistent/none.fasta", "GAATTC", "1", "linear"])


def test_bad_site_offset_and_shape_are_refused() -> None:
    bad_arguments = [
        ["", "1", "linear"],
        ["GAATXC", "1", "linear"],
        ["GAATTU", "1", "linear"],
        ["GAATT-", "1", "linear"],
        ["GAATTC", "-1", "linear"],
        ["GAATTC", "7", "linear"],
        ["GAATTC", "+1", "linear"],
        ["GAATTC", "1.0", "linear"],
        ["GAATTC", "", "linear"],
        ["GAATTC", "a", "linear"],
        ["GAATTC", "1", "Linear"],
        ["GAATTC", "1", "circ"],
        ["GAATTC", "1", ""],
    ]
    for site, offset, shape in bad_arguments:
        assert_refused([str(EXAMPLE), site, offset, shape])


def test_bad_fasta_files_are_refused() -> None:
    bad_files = [
        b"",
        b"\n\n",
        b"ACGT\n>p\nACGT\n",
        b">\nACGT\n",
        b">\tp1\nACGT\n",
        b">p1\n>p2\nACGT\n",
        b">p1\nACGT\n>p1\nGGCC\n",
        b">p1 x\nACGT\n>p1\tb\nGGCC\n",
        b">p1\nACXT\n",
        b">p1\nACGU\n",
        b">p1\nAC GT\n",
        b">p1\nAC-GT\n",
        b">p1\n",
    ]
    for content in bad_files:
        with_file(content, lambda path: assert_refused([str(path), "GAATTC", "1", "linear"]))
