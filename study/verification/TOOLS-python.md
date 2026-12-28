# Your tools: Python 3.12

Run Python with `./python`. The program is imported as `import app`.

**`crosshair`** looks for input that breaks a rule, by reasoning about the code. With `--report_all` it says one of: a
counterexample; `Confirmed over all paths`, which is a proof for every input; or `Not confirmed`, which is not a proof. Loops
over text or lists often end in `Not confirmed`. Rules can be on the program's functions or on small functions of your own that
call them:

```python
import icontract

@icontract.require(lambda m: m > 0)
@icontract.ensure(lambda m, result: 0 <= result < m)
def remainder(n: int, m: int) -> int:
    return n % m
```

    ./python -m crosshair check --analysis_kind=icontract --report_all --per_condition_timeout=10 rules.py

It exits 0 if it found no counterexample, even when nothing was confirmed.

**`icontract`** also checks those rules whenever the function runs. (`deal` is installed too, and is similar.)

**`hypothesis`** makes up random input, and shrinks any that fails:

```python
from hypothesis import given, settings, strategies as st

@settings(max_examples=500, deadline=None)
@given(st.lists(st.integers(0, 5)), st.integers(0, 5))
def test_never_longer(quality, limit):
    assert app.trimmed_length(quality, limit) <= len(quality)
```

**Every input up to a size**: loops with `itertools.product`.

**`pytest`** runs `test_*.py`: `./python -m pytest -q`. `./python -m mypy --strict` checks types.

Documentation: `./python -m pydoc NAME`, `./python -m crosshair check --help`, and the source under
`{TOOLS}/py-verify/lib/python3.12/site-packages`.
