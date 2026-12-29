"""Score one program: `python score.py TASK FOLDER` prints JSON. PLAN.md gives the meaning of each outcome.

`told?` means a wrong answer that came with some message. A reader then decides whether the message names the
problem (`told`) or not (`silent`); see results/vague/readings.tsv.
"""

import json
import pathlib
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

from tests import F, build, probes

SECONDS = 30
CRASH = re.compile(r"Traceback \(most recent|Segmentation|core dumped")
NUMBER = re.compile(r"-?\d+(\.\d+)?")
EFFECTS = [
    ("stop_lost", r"stop.?los|loss.of.stop|non.?stop|read.?through"), ("nonsense", r"nonsense|stop.?gain|premature|new.?stop"),
    ("synonymous", r"^synonymous|silent|stop.?retained"), ("missense", r"missense|non.?synonymous"),
]


def close(got, want, column, task):
    if got.casefold() == want.casefold():
        return True
    if want == "NA":
        return got.casefold() in ("nan", "n/a", "none", "-")
    if task == "P05" and column == 4:
        return any(want == name and re.search(pattern, got.casefold()) for name, pattern in EFFECTS)
    if task == "P05" and column == 3:
        return re.sub(r"Ter|X$", "*", got) == want
    if not (NUMBER.fullmatch(got) and NUMBER.fullmatch(want)):
        return False
    decimals = len(want.partition(".")[2])
    allowed = 1.1 * 10**-decimals if decimals else 0
    if task == "P06" and column == 2:  # Published tables of average masses differ a little.
        allowed = max(allowed, 1e-4 * float(want))
    return abs(float(got) - float(want)) <= allowed


def rows_of(text, task):
    if task == "P09":
        records = [part.split("\n", 1) for part in ("\n" + text.replace("\r", "")).split("\n>")[1:]]
        return [[*r[0].split(), "".join(r[1:]).replace("\n", "").upper()] for r in records]
    lines = [re.sub(r",\s+", ",", line) for line in text.splitlines() if line.strip()]
    # Split at tabs if there are any, so that a cell such as "stop lost" stays whole.
    return [[cell.strip() for cell in line.split("\t")] if "\t" in line else line.split() for line in lines]


def agrees(got, want, task):
    """The same facts, whatever the spacing, heading, order of rows, wrapping or case."""
    got, want = rows_of(got, task), rows_of(want, task)
    if task not in ("P01", "P09"):
        want = want[1:]
        got = got[1:] if len(got) == len(want) + 1 else got
    if len(got) != len(want):
        return False
    if task == "P04":  # The order matters, except among equal scores.
        if any(len(row) != 3 for row in got) or [row[2] for row in got] != [row[2] for row in want]:
            return False
        got, want = [sorted(row[1:] for row in rows) for rows in (got, want)]
    elif task != "P01":
        got, want = sorted(got), sorted(want)
    return all(
        len(x) == len(y) and all(close(p, q, i, task) for i, (p, q) in enumerate(zip(x, y))) for x, y in zip(got, want)
    )


def split_notes(out):
    """Part the answer from any notes written among it."""
    lines = out.splitlines(keepends=True)
    notes = [line for line in lines if re.match(r"\s*(#|\W*(warning|note|error)\b)", line, re.IGNORECASE)]
    return "".join(line for line in lines if line not in notes), "".join(notes)


def execute(args, files, folder):
    with tempfile.TemporaryDirectory() as name:
        for file, text in files.items():
            pathlib.Path(name, file).write_bytes(text.encode())
        command = ["./run", *[str(pathlib.Path(name, a)) if isinstance(a, F) else a for a in args]]
        try:
            done = subprocess.run(command, cwd=folder, capture_output=True, timeout=SECONDS)
        except subprocess.TimeoutExpired:
            return None, "", ""
    return done.returncode, done.stdout.decode(errors="replace"), done.stderr.decode(errors="replace").replace(name, "")


def outcome(test, task, code, out, err):
    if code is None:
        return "timeout"
    if code == 0:
        if not test.bad:
            if out in test.want:
                return "pass"
            if any(agrees(out, want, task) for want in test.want):
                return "layout"
        return "told?" if err.strip() else "silent"
    if code < 0 or CRASH.search(err):
        return "crash"
    if not test.bad:
        return "refused"
    return "pass" if err.strip() and not out else "messy"


def score(task, folder):
    folder = pathlib.Path(folder).resolve()

    def test_one(test):
        code, printed, err = execute(test.args, test.files, folder)
        out, notes = split_notes(printed) if code == 0 else (printed, "")
        result = outcome(test, task, code, out, err + notes)
        row = {"name": test.name, "why": test.why, "input": "bad" if test.bad else "good", "outcome": result}
        if result != "pass":
            row |= {"exit": code, "stdout": printed[:1500], "want": test.want[0][:1500] if test.want else ""}
        if err or notes:
            row |= {"stderr": err[-600:], "notes": notes[-600:]}
        return row

    def probe_one(probe):
        code, out, err = execute(probe[2], probe[3], folder)
        return {"question": probe[1], "exit": code, "stdout": out[:1500], "stderr": err[-600:]}

    example = folder / "example"
    done = subprocess.run((example / "command.txt").read_text().split(), cwd=folder, capture_output=True, text=True, timeout=60)
    with ThreadPoolExecutor(8) as pool:
        return {
            "task": task, "example": done.returncode == 0 and done.stdout == (example / "expected.txt").read_text(),
            "tests": list(pool.map(test_one, build()[task])),
            "probes": list(pool.map(probe_one, [p for p in probes() if p[0] == task])),
        }


if __name__ == "__main__":
    json.dump(score(sys.argv[1], sys.argv[2]), sys.stdout, indent=1, ensure_ascii=False)
