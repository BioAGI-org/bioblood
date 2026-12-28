"""Crosshair rules: the genetic code tables that app.py returns, for every valid table number."""

import icontract

import app

STANDARD = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"
MITOCHONDRIAL = "FFLLSSSSYY**CCWWLLLLPPPPHHQQRRRRIIMMTTTTNNKKSS**VVVVAAAADDEEGGGG"


@icontract.require(lambda number: number in ("1", "11", "2"))
@icontract.ensure(
    lambda number, result: result == (STANDARD if number in ("1", "11") else MITOCHONDRIAL),
    "table string matches the NCBI table",
)
def table_for(number: str) -> str:
    return app.genetic_code(number)
