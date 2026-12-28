"""Plant one mistake at a time. The same eight kinds, chosen by the same rules, in both languages.

Mistakes go only inside functions, and never in comments, text in quotes, or the first line of a
function. `run` and `main`, which only start the program, are left alone.
"""

import random
import re
from dataclasses import dataclass

TOKEN = re.compile(
    r"""(?P<comment>\#[^\n]*|//[/ ][^\n]*)|(?P<text>[a-z]*"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')
    |(?P<number>\b\d[\d_]*(?:\.\d+)?\b)|(?P<name>\b[A-Za-z_]\w*\b)
    |(?P<sign>=>|->|\.\.|//|&&|\|\||[=!<>+\-*/%]=|[^\s\w])""",
    re.VERBOSE,
)
COMPARE = {"<": "<=", "<=": "<", ">": ">=", ">=": ">", "==": "!=", "!=": "=="}
KINDS = ["comparison", "arithmetic", "number", "and-or", "missing not", "missing line", "swapped arguments", "wrong name"]


@dataclass(frozen=True)
class Token:
    kind: str
    word: str
    start: int
    end: int
    line: int


@dataclass(frozen=True)
class Mistake:
    kind: str
    line: int
    start: int
    end: int
    old: str
    new: str

    def plant(self, code):
        assert code[self.start : self.end] == self.old
        return code[: self.start] + self.new + code[self.end :]


def tokens_of(code, language):
    found = []
    for match in TOKEN.finditer(code):
        kind, word = match.lastgroup, match[0]
        if kind == "comment" and (word[0] == "#") != (language == "python"):
            # `//` is division in Python. Blood has no `#`.
            found.append(Token("sign", word[:2], match.start(), match.start() + 2, 0))
            continue
        if kind != "comment":
            found.append(Token(kind, word, match.start(), match.end(), 0))
    return [Token(t.kind, t.word, t.start, t.end, code.count("\n", 0, t.start)) for t in found]


def functions_of(lines, language):
    """(first line, end line) of each function's body."""
    bodies = []
    for at, line in enumerate(lines):
        found = re.match(r"(?:pub )?(?:def|fn) (\w+)", line)
        if not found or found[1] in ("run", "main"):
            continue
        end = at + 1
        if language == "python":
            while end < len(lines) and (lines[end] == "" or lines[end][0] in " )"):
                end += 1
        else:
            while lines[end] != "}" and not line.rstrip().endswith("}"):
                end += 1
        bodies.append((at, end))
    return bodies


def mistakes_in(code, language, rng):
    """Every place for each kind of mistake, as {kind: [Mistake]}."""
    lines = code.split("\n")
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line) + 1)
    tokens = tokens_of(code, language)
    found = {kind: [] for kind in KINDS}

    def add(kind, token, new):
        found[kind].append(Mistake(kind, token.line + 1, token.start, token.end, token.word, new))

    for first, end in functions_of(lines, language):
        body = [t for t in tokens if first < t.line < end]
        heading = [t for t in tokens if t.line == first]
        for i, t in enumerate(body):
            spaced = code[t.start - 1] == " " and code[t.end : t.end + 1] == " "
            after = body[i + 1].word if i + 1 < len(body) else ""
            if t.word in COMPARE and spaced:
                add("comparison", t, COMPARE[t.word])
            if spaced and t.word in ("+", "-", "+=", "-="):
                add("arithmetic", t, t.word.replace("+", "?").replace("-", "+").replace("?", "-"))
            if spaced and t.word in ("*", "/", "//", "%"):
                divide = "//" if language == "python" else "/"
                add("arithmetic", t, {"*": "/", "/": "*", "//": "*", "%": divide}[t.word])
            if t.kind == "number" and "." not in t.word:
                value = int(t.word.replace("_", ""))
                for new in {value + 1, max(value - 1, 0)} - {value}:
                    add("number", t, str(new))
            if t.word in ("and", "or", "&&", "||"):
                add("and-or", t, {"and": "or", "or": "and", "&&": "||", "||": "&&"}[t.word])
            if t.word == "not" and after != "in" or t.word == "!" and after != "=":
                gap = 1 if t.word == "not" else 0
                found["missing not"].append(Mistake("missing not", t.line + 1, t.start, t.end + gap, code[t.start : t.end + gap], ""))
            if t.kind == "name" and after == "(" and body[i + 1].start == t.end:
                found["swapped arguments"] += swaps(code, body, i + 1)

        # A whole statement that fits on one line.
        for at in range(first + 1, end):
            line = lines[at]
            text = line.strip()
            on_line = [t.word for t in body if t.line == at]
            level = sum(on_line.count(c) for c in "([{") - sum(on_line.count(c) for c in ")]}")
            if not on_line or level or text[0] in ")]}" or text.endswith((":", "{", ",")) or on_line[0] == "|":
                continue
            if at > 0 and lines[at - 1].rstrip().endswith((",", "(", "[")):
                continue
            start = starts[at] + len(line) - len(line.lstrip())
            new = "pass" if language == "python" else ""
            found["missing line"].append(Mistake("missing line", at + 1, start, starts[at] + len(line), text, new))

        found["wrong name"] += wrong_names(code, heading, body, rng)
    return found


def swaps(code, body, at):
    """Swap each pair of neighbouring arguments of the call whose `(` is body[at]."""
    level, pieces, start = 0, [], body[at].end
    for t in body[at:]:
        if t.word in "([{" and t.kind == "sign":
            level += 1
        elif t.word in ")]}" and t.kind == "sign":
            level -= 1
        if (level == 1 and t.word == ",") or level == 0:
            pieces.append((start, t.start))
            start = t.end
            if level == 0:
                break
    found = []
    for (a, b), (c, d) in zip(pieces, pieces[1:]):
        one, two = code[a:b].strip(), code[c:d].strip()
        if one and two and one != two:
            line = code.count("\n", 0, a) + 1
            found.append(Mistake("swapped arguments", line, a, d, code[a:d], code[a:d].replace(code[a:b], "\0", 1).replace(two, one).replace("\0", code[a:b].replace(one, two))))
    return found


def wrong_names(code, heading, body, rng):
    """Use another variable of the same function that has appeared by then."""
    declared = {}
    words = [t.word for t in heading]
    for i, t in enumerate(heading):
        if t.kind == "name" and i + 1 < len(words) and words[i + 1] == ":":
            declared.setdefault(t.word, -1)
    for i, t in enumerate(body):
        before = body[i - 1].word if i else ""
        after = body[i + 1].word if i + 1 < len(body) else ""
        starts_line = i == 0 or body[i - 1].line != t.line
        if t.kind == "name" and (before in ("let", "for") or (starts_line and after in ("=", ":", ","))):
            declared.setdefault(t.word, t.line)
    found = []
    for i, t in enumerate(body):
        before = body[i - 1].word if i else ""
        after = body[i + 1].word if i + 1 < len(body) else ""
        if t.word not in declared or t.kind != "name" or before in (".", "let", "for", "|") or after in ("=", ":", "=>", "("):
            continue
        # `Read { seq, quality: numbers }`: `seq` there is also the name of the field.
        if before in ("{", ",") and after in (",", "}") and re.search(r"[A-Z]\w* \{", code[code.rfind("\n", 0, t.start) : t.start]):
            continue
        others = sorted(n for n, line in declared.items() if n != t.word and line < t.line)
        if others:
            found.append(Mistake("wrong name", t.line + 1, t.start, t.end, t.word, rng.choice(others)))
    return found


def sample(code, language, most, seed):
    """Up to `most` mistakes of each kind."""
    rng = random.Random(f"{seed}")
    chosen = []
    for kind, places in mistakes_in(code, language, rng).items():
        chosen += rng.sample(places, min(most, len(places)))
    return chosen
