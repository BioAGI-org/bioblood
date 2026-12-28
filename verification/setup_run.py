"""Make the folder for one verification run: `python setup_run.py RUNS TOOLS PROGRAM python|blood [no-list]`.

With `no-list` the agent does not get the six properties (experiment B2).
"""

import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
runs, tools = (pathlib.Path(a).resolve() for a in sys.argv[1:3])
task, language = sys.argv[3:5]
no_list = sys.argv[5:] == ["no-list"]
folder = runs / f"{task}-{language}"
folder.mkdir(parents=True)
extension = "py" if language == "python" else "blood"
shutil.copy(ROOT / "planted" / language / f"{task}.{extension}", folder / f"app.{extension}")
shutil.copy(ROOT / "planted" / language / f"common.{extension}", folder)
shutil.copy(ROOT / "tasks" / task / "TASK.md", folder)
shutil.copytree(ROOT / "tasks" / task / "example", folder / "example")
if not no_list:
    shutil.copy(HERE / "properties" / f"{task}.md", folder / "PROPERTIES.md")
(folder / "TOOLS.md").write_text((HERE / f"TOOLS-{language}.md").read_text().replace("{TOOLS}", str(tools)))
prompt = (HERE / ("PROMPT-no-list.md" if no_list else "PROMPT.md")).read_text().replace("{LANGUAGE}", language.capitalize())
(folder / "JOB.md").write_text(prompt.replace("{APP}", f"app.{extension}").replace("{COMMON}", f"common.{extension}"))


def script(name, text):
    (folder / name).write_text("#!/bin/sh\n" + text)
    (folder / name).chmod(0o755)


script("verify", 'echo "not written yet" >&2\nexit 1\n')
if language == "python":
    script("python", f'exec "{tools}/py-verify/bin/python" "$@"\n')
else:
    script("blood", f'exec "{tools}/blood" "$@"\n')
    (folder / "package.blood").write_text('Package { name: "app", toolchain: "0.0.25", entry: "app.main" }\n')
    for command in (["pkg", "add", "verify", "--test"], ["check"]):
        subprocess.run(["./blood", *command], cwd=folder, check=True, capture_output=True)
    source = next(pathlib.Path.home().glob(".cache/blood/v1/pkgs/*/pbt.blood")).parent
    shutil.copy(source / "README.md", folder / "VERIFY.md")
