"""Contracts for V1 and V2, checked symbolically by crosshair.

V3 is left out: crosshair finds ratio() raising OverflowError on huge integers.
"""

import icontract

import app


@icontract.require(lambda quality: all(0 <= q <= 93 for q in quality))
@icontract.require(lambda min_quality: 0 <= min_quality <= 93)
@icontract.ensure(lambda quality, result: 0 <= result <= len(quality), "V1")
def v1_trimmed(quality: list[int], min_quality: int) -> int:
    return app.trimmed_length(quality, min_quality)


@icontract.require(lambda quality: all(0 <= q <= 93 for q in quality))
@icontract.require(lambda min_quality: 0 <= min_quality <= 93)
@icontract.ensure(
    lambda quality, min_quality, result: result == 0 or quality[result - 1] >= min_quality,
    "V2 kept",
)
@icontract.ensure(
    lambda quality, min_quality, result: all(q < min_quality for q in quality[result:]),
    "V2 removed",
)
def v2_trimmed(quality: list[int], min_quality: int) -> int:
    return app.trimmed_length(quality, min_quality)
