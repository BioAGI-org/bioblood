"""Make the folder for one run and print the agent's prompt: `python setup_run.py RUNS TASK ARM TRY`."""

import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
runs, task, arm, attempt = pathlib.Path(sys.argv[1]).resolve(), *sys.argv[2:]
tools = runs.parent / "tools"
folder = runs / f"{task}-{arm}-{attempt}"
shutil.copytree(ROOT / "tasks" / task, folder)
(folder / "TOOLS.md").write_text((ROOT / "arms" / f"{arm}.md").read_text().replace("{TOOLS}", str(tools)))


def script(name, text):
    (folder / name).write_text("#!/bin/sh\n" + text)
    (folder / name).chmod(0o755)


if arm.startswith("py"):
    script("python", f'exec "{tools}/{arm}/bin/python" "$@"\n')
    script("run", 'exec "$(dirname "$0")/python" "$(dirname "$0")/app.py" "$@"\n')
    (folder / "app.py").write_text('import sys\n\nprint("not written yet", file=sys.stderr)\nsys.exit(1)\n')
else:
    script("blood", f'exec "{tools}/blood" "$@"\n')
    script("build.sh", 'cd "$(dirname "$0")" && ./blood build app.main -o ./app.bin\n')
    script("run", 'exec "$(dirname "$0")/app.bin" "$@"\n')
    (folder / "package.blood").write_text(
        'Package {\n    name: "app"\n    version: "0.1.0"\n    toolchain: "0.0.25"\n    entry: "app.main"\n}\n'
    )
    (folder / "app.blood").write_text(
        "namespace app\n\npub fn main() -> u8 {\n    provide { std.sys.Host } {\n"
        '        std.sys.Stdio.eprintln("not written yet")\n        1\n    }\n}\n'
    )
    commands = [["pkg", "add", "verify", "--test"]]
    if arm == "bl-lib":
        source = "github:BioAGI-org/bioblood@v0.2.0"
        commands.append(["pkg", "add", source, "--name", "bio", "--caps", "Scheduler"])
    for command in [*commands, ["check"]]:
        subprocess.run(["./blood", *command], cwd=folder, check=True, capture_output=True)
prompt = (ROOT / "arms" / "PROMPT.md").read_text()
print(prompt.replace("{FOLDER}", str(folder)).replace("{LANGUAGE}", "Python" if arm.startswith("py") else "Blood"))
