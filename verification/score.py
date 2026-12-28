"""Run each agent's checks against the mistakes that were silent in experiment A.

    python verification/score.py RUNS WORK [WORKERS [RESULTS]]

RESULTS is a folder under results/, `verification` unless given.
"""

import json
import pathlib
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "planted")]
import analyse

LIMIT = 300  # Far over the 60 seconds the checks may take, because many run at once.
BEST = {"python": {"compile", "mypy"}, "blood": {"compile"}}


def mistakes(task, language):
    return [
        row for row in analyse.ROWS
        if row["unit"] == task and row["language"] == language and analyse.outcome(row, BEST[language]) == "silent"
    ]


def plant(original, current, row):
    """Put the mistake into the agent's copy, at the same line of code. None if that line has gone."""
    lines = original.split("\n")
    first, height = row["line"] - 1, row["old"].count("\n") + 1
    # Find the mistake again from its line and text: the record keeps no column.
    block = "\n".join(lines[first : first + height])
    changed = row["planted_block"]
    before = "\n".join(lines[:first]) + "\n"
    place = ("\n" + before).count("\n" + block + "\n")
    at = -1
    text = "\n" + current
    for _ in range(place + 1):
        at = text.find("\n" + block + "\n", at + 1)
        if at < 0:
            return None
    return (text[: at + 1] + changed + text[at + 1 + len(block) :])[1:]


def verify(folder):
    try:
        done = subprocess.run(["./verify"], cwd=folder, capture_output=True, text=True, errors="replace", timeout=LIMIT)
    except subprocess.TimeoutExpired:
        return "timeout", ""
    except OSError as error:
        return "cannot run", str(error)
    return ("quiet" if done.returncode == 0 else "caught"), (done.stdout + done.stderr)[-500:]


def attempt(job):
    runs, work, task, language, number, row = job
    name = f"app.{'py' if language == 'python' else 'blood'}"
    folder = work / f"{task}-{language}-{number}"
    shutil.copytree(runs / f"{task}-{language}", folder, symlinks=True, ignore=shutil.ignore_patterns(
        "__pycache__", ".hypothesis", ".mypy_cache", ".pytest_cache", ".crosshair*"))
    result = {"program": task, "language": language, "number": number}
    if row:
        result |= {key: row[key] for key in ("kind", "line", "old", "new")}
        original = (ROOT / "planted" / language / name.replace("app", task)).read_text()
        code = plant(original, (folder / name).read_text(), row)
        if code is None:
            return result | {"outcome": "line gone", "said": ""}
        (folder / name).write_text(code)
    outcome, said = verify(folder)
    return result | {"outcome": outcome, "said": said}


def with_blocks():
    """Add to each row the whole changed lines, by planting the same sample again."""
    sys.path[:0] = [str(ROOT), str(ROOT / "hidden")]
    from run import MOST, SEED
    from mutate import sample

    codes = {}
    for row in analyse.ROWS:
        key = row["language"], row["unit"]
        if key not in codes:
            code = (ROOT / "planted" / key[0] / f"{key[1]}.{'py' if key[0] == 'python' else 'blood'}").read_text()
            codes[key] = code, sample(code, key[0], MOST, f"{SEED} {key[0]} {key[1]}")
        code, chosen = codes[key]
        mistake = chosen[row["number"] - 1]
        assert (mistake.kind, mistake.line, mistake.old, mistake.new) == (row["kind"], row["line"], row["old"], row["new"])
        height = row["old"].count("\n") + 1
        planted = mistake.plant(code).split("\n")
        grown = row["new"].count("\n") + 1
        row["planted_block"] = "\n".join(planted[row["line"] - 1 : row["line"] - 1 + max(1, grown)])
        assert planted[row["line"] - 1 + grown :] == code.split("\n")[row["line"] - 1 + height :]


def main():
    runs, work = (pathlib.Path(a).resolve() for a in sys.argv[1:3])
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 24
    with_blocks()
    jobs = []
    for task in analyse.UNITS:
        if task == "common":
            continue
        for language in ("python", "blood"):
            # Numbers below 0 are the correct program, to look for false alarms.
            jobs += [(runs, work, task, language, n, None) for n in (-1, -2, -3)]
            jobs += [(runs, work, task, language, row["number"], row) for row in mistakes(task, language)]
    out = ROOT / "results" / (sys.argv[4] if len(sys.argv) > 4 else "verification")
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(workers) as pool, open(out / "checks.jsonl", "w") as file:
        for result in pool.map(attempt, jobs):
            file.write(json.dumps(result) + "\n")


if __name__ == "__main__":
    main()
