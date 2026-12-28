"""Find the database proteins most like a query protein.

Usage: ./run query.fasta database.fasta TOP

Scores every database protein against the single query protein with
Smith-Waterman local alignment, BLOSUM62 scores, and affine gaps
(first gap letter costs 11, each further gap letter costs 1).
"""

import os
import re
import sys

GAP_OPEN = 11      # cost of the first letter of a gap
GAP_EXTEND = 1     # cost of each further letter of a gap
NEG = -(10 ** 18)  # "minus infinity" for gap states that do not exist yet

MATRIX_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blosum62.txt")


class Refuse(Exception):
    """Input is not valid. The message goes to stderr; nothing goes to stdout."""


def load_matrix(path):
    """Return (letters, scores) where scores[a][b] is the BLOSUM62 score of a against b."""
    letters = None
    scores = {}
    with open(path, encoding="ascii") as handle:
        for line in handle:
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.split()
            if letters is None:
                letters = parts
                continue
            row = parts[0]
            values = [int(v) for v in parts[1:]]
            if len(values) != len(letters):
                raise ValueError("bad row in substitution matrix: " + row)
            scores[row] = dict(zip(letters, values))
    if letters is None or len(letters) != 24:
        raise ValueError("substitution matrix must have 24 letters")
    return letters, scores


MATRIX_LETTERS, MATRIX = load_matrix(MATRIX_PATH)
ALLOWED = set(MATRIX_LETTERS) | {"U", "O"}
ALIAS = {"U": "X", "O": "X"}


def read_fasta(path):
    """Return a list of (id, sequence) records. Refuse anything that is not valid FASTA."""
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError:
        raise Refuse("cannot read file: " + path)

    text = data.decode("latin-1")
    records = []
    current = None
    for raw in text.split("\n"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith(">"):
            ident = re.match(r"[^ \t]*", line[1:]).group(0)
            if ident == "":
                raise Refuse("empty record id in " + path)
            current = (ident, [])
            records.append(current)
        else:
            if current is None:
                raise Refuse("text before the first record in " + path)
            current[1].append(line)

    if not records:
        raise Refuse("no records in " + path)

    result = []
    seen = set()
    for ident, lines in records:
        if ident in seen:
            raise Refuse("duplicate id %r in %s" % (ident, path))
        seen.add(ident)
        sequence = "".join(lines).upper()
        if sequence == "":
            raise Refuse("empty sequence for id %r in %s" % (ident, path))
        bad = sorted({c for c in sequence if c not in ALLOWED})
        if bad:
            raise Refuse("letter(s) %r not allowed for id %r in %s" % ("".join(bad), ident, path))
        result.append((ident, "".join(ALIAS.get(c, c) for c in sequence)))
    return result


def best_local_score(query, profiles, target):
    """Smith-Waterman (Gotoh affine gaps) best local score of query against target.

    profiles[c][j] is the substitution score of target letter c against query[j].
    """
    n = len(query)
    h_row = [0] * (n + 1)      # H of the previous target position, columns 0..n
    f_col = [NEG] * (n + 1)    # best score ending in a gap along the target direction
    best = 0
    for c in target:
        prof = profiles[c]
        diag = 0               # H[i-1][j-1]
        left = 0               # H[i][j-1]
        e = NEG                # best score ending in a gap along the query direction
        for j in range(1, n + 1):
            up = h_row[j]      # H[i-1][j], read before it is overwritten
            e_new = e - GAP_EXTEND
            t = left - GAP_OPEN
            if t > e_new:
                e_new = t
            f = f_col[j] - GAP_EXTEND
            t = up - GAP_OPEN
            if t > f:
                f = t
            f_col[j] = f
            h = diag + prof[j - 1]
            if e_new > h:
                h = e_new
            if f > h:
                h = f
            if h < 0:
                h = 0
            h_row[j] = h
            diag = up
            left = h
            e = e_new
            if h > best:
                best = h
    return best


def build_profiles(query):
    return {c: [MATRIX[c][q] for q in query] for c in MATRIX_LETTERS}


def parse_top(text):
    if not re.fullmatch(r"[0-9]+", text) or int(text) < 1:
        raise Refuse("TOP must be a whole number of 1 or more")
    return int(text)


def main(argv):
    if len(argv) != 3:
        raise Refuse("usage: ./run query.fasta database.fasta TOP")
    query_path, database_path, top_text = argv
    top = parse_top(top_text)

    queries = read_fasta(query_path)
    if len(queries) != 1:
        raise Refuse("the query file must have exactly one record")
    _, query = queries[0]

    database = read_fasta(database_path)

    profiles = build_profiles(query)
    hits = []
    for ident, sequence in database:
        score = best_local_score(query, profiles, sequence)
        if score > 0:
            hits.append((ident, score))

    # sorted() is stable, so equal scores keep database order.
    hits.sort(key=lambda hit: -hit[1])

    out = ["rank\tid\tscore\n"]
    for rank, (ident, score) in enumerate(hits[:top], start=1):
        out.append("%d\t%s\t%d\n" % (rank, ident, score))
    sys.stdout.write("".join(out))
    return 0


if __name__ == "__main__":
    try:
        code = main(sys.argv[1:])
    except Refuse as problem:
        print("error: " + str(problem), file=sys.stderr)
        sys.exit(1)
    except Exception as problem:  # never show a trace
        print("error: " + str(problem), file=sys.stderr)
        sys.exit(1)
    sys.exit(code)
