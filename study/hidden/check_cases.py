"""Check that every case is refused, or not, as its author meant; then write the worked examples."""
import pathlib
import re

from cases import EXAMPLES, F, build
from reference import PIPELINES, Refuse


def answer(task, args, files):
    """The expected output, or None for a refusal."""
    try:
        return PIPELINES[task](*[files[a] if isinstance(a, F) else a for a in args])
    except (Refuse, KeyError, TypeError) as error:
        if isinstance(error, KeyError) and error.args[0] not in args:
            raise
        return None


if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parent.parent
    for task, cases in build().items():
        covered = set()
        for case in cases:
            got = answer(task, case.args, case.files)
            assert (got is None) == case.bad, (task, case.name, got)
            covered |= set(re.findall(r"[RG]\d+", case.covers))
        stated = set(re.findall(r"\*\*(R\d+)\.\*\*", (root / "tasks" / task / "TASK.md").read_text()))
        print(task, len(cases), "tests,", sum(c.bad for c in cases), "refusals, not covered:", sorted(stated - covered) or "none")
        folder = root / "tasks" / task / "example"
        folder.mkdir(exist_ok=True)
        args, files = EXAMPLES[task]
        for name, text in files.items():
            (folder / name).write_text(text)
        (folder / "expected.txt").write_text(answer(task, args, files))
        shown = [f"example/{a}" if isinstance(a, F) else a for a in args]
        (folder / "command.txt").write_text("./run " + " ".join(shown) + "\n")
