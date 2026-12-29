"""Make the folder for one run and print the agent's prompt: `python setup_run.py RUNS TASK TRY [ARM]`.

Without ARM it does what it did for the pilot. The arms are those of SENTENCE.md and CLEARER.md, for run_agent.sh.
"""

import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
SENTENCES = {
    "asked": "Stop if the file is damaged, and tell me about anything odd.",
    "clearer": "Stop if the file is damaged. Unusual but valid data is not damage: carry on, and tell me about it.",
}
runs, task, attempt = pathlib.Path(sys.argv[1]).resolve(), *sys.argv[2:4]
arm = sys.argv[4] if len(sys.argv) > 4 else "request"
tools = runs.parent / "tools"
folder = runs / f"{task}-{arm}-{attempt}"
folder.mkdir(parents=True)
shutil.copytree(HERE.parent / "tasks" / task / "example", folder / "example")
if task == "P04":
    shutil.copy(HERE.parent / "tasks/P04/blosum62.txt", folder)
request = (HERE / "requests" / f"{task}.md").read_text()
if arm in SENTENCES:
    first, rest = request.split("\n", 1)
    request = f"{first} {SENTENCES[arm]}\n{rest}"
(folder / "REQUEST.md").write_text(request)
(folder / "TOOLS.md").write_text((HERE.parent / "arms/py-lib.md").read_text().replace("{TOOLS}", str(tools)))
for name, text in {
    "python": f'exec "{tools}/py-lib/bin/python" "$@"\n',
    "run": 'exec "$(dirname "$0")/python" "$(dirname "$0")/app.py" "$@"\n',
}.items():
    (folder / name).write_text("#!/bin/sh\n" + text)
    (folder / name).chmod(0o755)
(folder / "app.py").write_text('import sys\n\nprint("not written yet", file=sys.stderr)\nsys.exit(1)\n')
print((HERE / "PROMPT.md").read_text().replace("{FOLDER}", str(folder) if arm == "request" else str(pathlib.Path.home() / "Build/job")))
