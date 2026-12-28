"""Proofs by crosshair: each rule holds for every input of its type (no size limit)."""

import icontract

import app
import common

S1 = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
S2 = "FFLLSSSSYY**CCWWLLLLPPPPHHQQRRRRIIMMTTTTNNKKSS**VVVVAAAADDEEGGGG"


@icontract.require(lambda number: number in ("1", "11", "2"))
@icontract.ensure(lambda number, result: result == (S1 if number in ("1", "11") else S2))
def code_for(number: str) -> str:
    return app.genetic_code(number)


@icontract.ensure(lambda number, result: result == (number not in ("1", "11", "2")))
def refuses_table(number: str) -> bool:
    try:
        app.genetic_code(number)
    except common.Refuse:
        return True
    return False
