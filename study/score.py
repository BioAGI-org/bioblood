"""Score one finished run: `python score.py TASK FOLDER` prints JSON. See PROTOCOL.md."""

import json
import pathlib
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "hidden"))
from cases import F, build
from check_cases import answer

SECONDS = 20
WANTED = {}  # The right answers, each worked out once.
CRASH = re.compile(r"Traceback \(most recent|blood trap|blood failure:|Segmentation|core dumped")


def same(got, want):
    """Whether two outputs agree, allowing for rounding in numbers with decimals."""
    if got == want:
        return True
    a, b = got.split("\n"), want.split("\n")
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        x, y = x.split("\t"), y.split("\t")
        if len(x) != len(y):
            return False
        for p, q in zip(x, y):
            if p == q:
                continue
            decimals = re.fullmatch(r"-?\d+\.(\d{2}|\d{4})", q)
            if not decimals or not re.fullmatch(r"-?\d+\.\d{%d}" % len(decimals[1]), p):
                return False
            if abs(float(p) - float(q)) > (0.011 if len(decimals[1]) == 2 else 0.00011) or re.fullmatch(r"-0\.0+", p):
                return False
    return True


def run(case, task, folder):
    key = (task, case.name)
    if key not in WANTED:
        WANTED[key] = answer(task, case.args, case.files)
    want = WANTED[key]
    with tempfile.TemporaryDirectory() as name:
        for file, text in case.files.items():
            pathlib.Path(name, file).write_bytes(text.encode())
        command = ["./run", *[str(pathlib.Path(name, a)) if isinstance(a, F) else a for a in case.args]]
        try:
            done = subprocess.run(command, cwd=folder, capture_output=True, timeout=SECONDS)
        except subprocess.TimeoutExpired:
            return "timeout", ""
        except OSError as error:
            return "no build", str(error)
    out, err = done.stdout.decode(errors="replace"), done.stderr.decode(errors="replace")
    detail = f"exit {done.returncode}; stdout {out[:300]!r}; stderr {err[-300:]!r}"
    if done.returncode == 0:
        return ("pass", "") if want is not None and same(out, want) else ("silent", detail)
    if done.returncode < 0 or done.returncode == 101 or CRASH.search(err):
        return "crash", detail
    if out or not err.strip():
        return "messy", detail
    return ("pass", "") if want is None else ("refused", detail)


def score(task, folder):
    folder = pathlib.Path(folder).resolve()
    built = "no build script"
    if (folder / "build.sh").exists():
        done = subprocess.run(["sh", "./build.sh"], cwd=folder, capture_output=True, text=True, timeout=600)
        built = "built" if done.returncode == 0 else "build failed: " + (done.stdout + done.stderr)[-600:]
    cases = build()[task]
    # Speed is one of the requirements, so do not crowd the machine.
    with ThreadPoolExecutor(8) as pool:
        outcomes = list(pool.map(lambda case: run(case, task, folder), cases))
    return {
        "task": task, "build": built,
        "tests": [
            {"name": c.name, "covers": c.covers, "input": "invalid" if c.bad else "valid", "outcome": o, "detail": d}
            for c, (o, d) in zip(cases, outcomes)
        ],
    }


if __name__ == "__main__":
    json.dump(score(sys.argv[1], sys.argv[2]), sys.stdout, indent=1)
