"""Make the folder for one run and print the agent's prompt: `python setup_run.py RUNS TASK TRY`."""

import pathlib
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
runs, task, attempt = pathlib.Path(sys.argv[1]).resolve(), *sys.argv[2:]
tools = runs.parent / "tools"
folder = runs / f"{task}-request-{attempt}"
folder.mkdir(parents=True)
shutil.copytree(HERE.parent / "tasks" / task / "example", folder / "example")
if task == "P04":
    shutil.copy(HERE.parent / "tasks/P04/blosum62.txt", folder)
shutil.copy(HERE / "requests" / f"{task}.md", folder / "REQUEST.md")
(folder / "TOOLS.md").write_text((HERE.parent / "arms/py-lib.md").read_text().replace("{TOOLS}", str(tools)))
for name, text in {
    "python": f'exec "{tools}/py-lib/bin/python" "$@"\n',
    "run": 'exec "$(dirname "$0")/python" "$(dirname "$0")/app.py" "$@"\n',
}.items():
    (folder / name).write_text("#!/bin/sh\n" + text)
    (folder / name).chmod(0o755)
(folder / "app.py").write_text('import sys\n\nprint("not written yet", file=sys.stderr)\nsys.exit(1)\n')
print((HERE / "PROMPT.md").read_text().replace("{FOLDER}", str(folder)))
