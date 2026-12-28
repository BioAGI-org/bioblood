import icontract

import app


@icontract.require(lambda barcode, seq: len(seq) >= len(barcode) and 1 <= len(barcode) <= 4)
@icontract.ensure(lambda barcode, seq, result: result == sum(1 for at in range(len(barcode)) if barcode[at] != seq[at]))
def mismatch_count(barcode: str, seq: str) -> int:
    return app.mismatches(barcode, seq)
