"""Contracts for crosshair (and icontract at run time), run by ./verify. They call the program's own functions."""

import icontract

import app
import common

LETTERS = "ACGTRYSWKMBDHVN"


@icontract.require(lambda seq: all(c in LETTERS for c in seq))
@icontract.ensure(lambda seq, result: len(result) == len(seq))
@icontract.ensure(lambda result: all(c in LETTERS for c in result))
def rc_keeps_length_and_letters(seq: str) -> str:
    return common.reverse_complement(seq)


@icontract.require(lambda seq: all(c in LETTERS for c in seq))
@icontract.ensure(lambda seq, result: result == seq)
def rc_twice_is_identity(seq: str) -> str:
    return common.reverse_complement(common.reverse_complement(seq))


@icontract.require(lambda seq: len(seq) > 0 and all(c in LETTERS for c in seq))
@icontract.ensure(lambda seq, result: "".join(result.split("\n")) == seq)
@icontract.ensure(lambda result: all(len(line) <= 60 for line in result.split("\n")))
def wrap_keeps_letters_and_width(seq: str) -> str:
    return app.wrapped(seq, 60)
