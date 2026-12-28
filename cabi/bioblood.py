"""Call BioBlood from Python. Run cabi/build.sh first to make the library.

>>> import bioblood
>>> bioblood.score("GATTACA", "GATCA")
3.0
>>> print(bioblood.align("GATTACA", "GCATGCTTACAG", local=True, mismatch=-1.0))
target            2 TTACA  7
                  0 |||||  5
query             6 TTACA 11
<BLANKLINE>
>>> bioblood.search("MKTAYIAKQR", ["GGGGGGGG", "MKTAYIGKQR"])
[0, 45]
"""

import ctypes
import pathlib
from array import array

LIBRARY = pathlib.Path(__file__).resolve().parent.parent / "build" / "libbio.so"
_bio = ctypes.CDLL(str(LIBRARY))


class _Settings(ctypes.Structure):
    """The same six fields as `Settings` in cabi.blood."""

    _fields_ = [
        ("local", ctypes.c_uint32),
        ("blosum62", ctypes.c_uint32),
        ("match_score", ctypes.c_double),
        ("mismatch_score", ctypes.c_double),
        ("open", ctypes.c_double),
        ("extend", ctypes.c_double),
    ]


for _name in ("bio_score", "bio_align", "bio_search"):
    getattr(_bio, _name).restype = ctypes.c_int64


def _call(function, *arguments):
    """Call `function`, passing each bytes or array as a pointer and a length."""
    flat = []
    for argument in arguments:
        if isinstance(argument, bytes):
            flat += [ctypes.c_char_p(argument), ctypes.c_size_t(len(argument))]
        elif isinstance(argument, array):
            address, length = argument.buffer_info()
            flat += [ctypes.c_void_p(address), ctypes.c_size_t(length)]
        else:
            flat.append(ctypes.byref(argument))
    result = function(*flat)
    if _bio.blood_last_trap_code():
        raise RuntimeError("BioBlood stopped: this is a bug")
    if result == -1:
        raise ValueError("these sequences cannot be aligned with these scores")
    return result


def _settings(local, blosum62, match, mismatch, open, extend):
    return _Settings(local, blosum62, match, mismatch, open, extend)


def score(target, query, *, local=False, blosum62=False, match=1.0, mismatch=0.0, open=-1.0, extend=-1.0):
    """Return the score of the best alignment."""
    answer = array("d", [0.0])
    settings = _settings(local, blosum62, match, mismatch, open, extend)
    _call(_bio.bio_score, target.encode(), query.encode(), settings, answer)
    return answer[0]


def align(target, query, *, local=False, blosum62=False, match=1.0, mismatch=0.0, open=-1.0, extend=-1.0):
    """Return one of the best alignments, laid out for reading."""
    settings = _settings(local, blosum62, match, mismatch, open, extend)
    # Each block of 60 columns takes three lines of up to 100 characters.
    text = array("B", bytes(((len(target) + len(query)) // 60 + 3) * 300))
    length = _call(_bio.bio_align, target.encode(), query.encode(), settings, text)
    return text[:length].tobytes().decode()


def search(query, targets):
    """Return the best local score of `query` with each target, using every processor core."""
    encoded = [target.encode() for target in targets]
    ends, end = array("Q"), 0
    for target in encoded:
        end += len(target)
        ends.append(end)
    scores = array("q", bytes(8 * len(encoded)))
    _call(_bio.bio_search, query.encode(), b"".join(encoded), ends, scores)
    return scores.tolist()


if __name__ == "__main__":
    import doctest

    raise SystemExit(doctest.testmod().failed)
