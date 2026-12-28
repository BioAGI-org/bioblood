"""Plant every sampled mistake, try to notice it, and write results/planted/mistakes.jsonl.

    python planted/run.py TOOLS WORK [WORKERS]

TOOLS holds `py` (Python with mypy) and `blood`. WORK is an empty folder for the planted programs.
"""

import collections
import json
import os
import pathlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "hidden"), str(ROOT / "planted")]
import score
from cases import build
from mutate import sample

UNITS = ["common"] + [f"P{n:02}" for n in range(1, 11)]
# The shared file is tested through the programs that between them use nearly all of it.
TESTED_BY = {unit: [unit] for unit in UNITS} | {"common": ["P02", "P03", "P07"]}
MOST, SEED = 10, 494
MEMORY = "ulimit -v 4000000\n"
CASES = build()


def tool(command, folder):
    done = subprocess.run(command, cwd=folder, capture_output=True, text=True, timeout=600)
    return done.returncode, (done.stdout + done.stderr)[-400:]


def make(language, folder, task, tools, unit, code):
    """Write one program, with `code` in place of the unit's own. Returns what the checkers say."""
    folder.mkdir(parents=True)
    extension = "py" if language == "python" else "blood"
    for name in ("common", task):
        text = code if name == unit else (ROOT / "planted" / language / f"{name}.{extension}").read_text()
        (folder / f"{'app' if name == task else name}.{extension}").write_text(text)
    if language == "python":
        python = tools / "py/bin/python"
        (folder / "run").write_text(f'#!/bin/sh\n{MEMORY}exec "{python}" "$(dirname "$0")/app.py" "$@"\n')
        said = {
            "compile": tool([python, "-m", "py_compile", "app.py", "common.py"], folder),
            "mypy": tool([python, "-m", "mypy", "--strict", "--cache-dir=.mypy", "app.py", "common.py"], folder),
        }
    else:
        blood = tools / "blood"
        (folder / "package.blood").write_text('Package { name: "app", toolchain: "0.0.25", entry: "app.main" }\n')
        (folder / "run").write_text(f'#!/bin/sh\n{MEMORY}exec "$(dirname "$0")/app.bin" "$@"\n')
        said = {"compile": tool([blood, "check"], folder)}
        if said["compile"][0] == 0:
            code, text = tool([blood, "build", "app.main", "-o", "./app.bin"], folder)
            if code:
                raise RuntimeError(f"checked but did not build: {folder}: {text}")
    (folder / "run").chmod(0o755)
    return said


def attempt(job):
    language, unit, number, mistake, tools, work = job
    extension = "py" if language == "python" else "blood"
    code = (ROOT / "planted" / language / f"{unit}.{extension}").read_text()
    if mistake:
        code = mistake.plant(code)
    outcomes, caught, messages = collections.Counter(), set(), []
    example = ""
    for task in TESTED_BY[unit]:
        folder = work / f"{language}-{unit}-{number}-{task}"
        for checker, (status, text) in make(language, folder, task, tools, unit, code).items():
            if status:
                caught.add(checker)
                messages.append(text)
        if "compile" in caught:
            continue
        slow = 0
        for case in CASES[task]:
            if slow == 2:
                break
            outcome, detail = score.run(case, task, folder)
            slow += outcome == "timeout"
            outcomes[f"{'invalid' if case.bad else 'valid'} {outcome}"] += 1
            if outcome == "silent" and (not example or not case.bad):
                example = f"{case.name}: {detail}"
    row = {"language": language, "unit": unit, "number": number}
    if mistake:
        row |= {"kind": mistake.kind, "line": mistake.line, "old": mistake.old, "new": mistake.new}
    return row | {"caught_by": sorted(caught), "outcomes": outcomes, "message": messages[:1], "example": example}


def main():
    tools, work = (pathlib.Path(a).resolve() for a in sys.argv[1:3])
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    jobs = []
    for language, extension in (("python", "py"), ("blood", "blood")):
        for unit in UNITS:
            code = (ROOT / "planted" / language / f"{unit}.{extension}").read_text()
            # Number 0 has no mistake, to show that the method itself raises no alarm.
            mistakes = [None, *sample(code, language, MOST, f"{SEED} {language} {unit}")]
            jobs += [(language, unit, n, m, tools, work) for n, m in enumerate(mistakes)]
    # Work these out first: they are slow, and would hold up the timing of the programs.
    for task, cases in CASES.items():
        names = [case.name for case in cases]
        assert len(set(names)) == len(names), task
        for case in cases:
            score.WANTED[task, case.name] = score.answer(task, case.args, case.files)
    out = ROOT / "results" / "planted"
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(workers) as pool, open(out / "mistakes.jsonl", "w") as file:
        for row in pool.map(attempt, jobs):
            file.write(json.dumps(row) + "\n")
            file.flush()
            if row["number"] == 0 and (row["caught_by"] or any(not k.endswith(" pass") for k in row["outcomes"])):
                raise SystemExit(f"the correct program failed: {row}")


if __name__ == "__main__":
    main()
