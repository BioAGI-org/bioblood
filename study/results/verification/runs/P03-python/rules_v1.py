import icontract
import app
import common


@icontract.require(lambda pair: len(pair) == 2 and common.all_in(pair, "ACGT"))
@icontract.ensure(lambda pair, result: 0 <= result < len(app.PAIRS))
@icontract.ensure(lambda pair, result: app.pair_place(common.reverse_complement(pair)) == result)
def v1_place(pair: str) -> int:
    return app.pair_place(pair)
