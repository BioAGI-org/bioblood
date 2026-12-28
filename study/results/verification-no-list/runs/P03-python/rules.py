"""Rules for crosshair. Each one is a small function that calls app.py."""

import icontract

import app
import common


@icontract.require(lambda pair: len(pair) == 2 and common.all_in(pair, "ACGT"))
@icontract.ensure(lambda pair, result: 0 <= result < 10)
@icontract.ensure(lambda pair, result: app.PAIRS[result] in (pair, common.reverse_complement(pair)))
def pair_place_rule(pair: str) -> int:
    return app.pair_place(pair)
