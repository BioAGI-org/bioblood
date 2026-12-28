"""Properties for crosshair to try to break. Run with --analysis_kind=icontract."""

import icontract

import app
import common


@icontract.ensure(lambda seq, result: result == (seq[:-1] if seq.endswith("*") else seq))
def strip_stop(seq: str) -> str:
    return app.without_stop(seq)


@icontract.ensure(lambda protein, result: result >= 0 and result % 5 == 0)
def extinction_value(protein: str) -> int:
    return app.extinction(protein)


@icontract.ensure(lambda value, result: not (result.startswith("-") and float(result) == 0))
def fixed_two(value: float) -> str:
    return common.fixed(value, 2)
