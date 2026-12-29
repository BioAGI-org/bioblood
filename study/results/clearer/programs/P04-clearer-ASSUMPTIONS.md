# Assumptions and decisions

The request left the points below open. Each one is my decision; change `app.py` if the scientist wants otherwise.

## Scoring
- **Algorithm:** local Smith-Waterman (best local alignment score, floored at 0). Scores are raw integers; no E-values or bit scores.
- **Matrix:** read from `blosum62.txt` in this folder, not Biopython's built-in BLOSUM62. The file has 24 letters (A R N D C Q E G H I L K M F P S T W Y V B Z X *) and is checked for shape and symmetry.
- **Gaps:** a gap of length n costs 11 + (n-1)×1, i.e. 10+n. Implemented with Bio's `PairwiseAligner`, checked against an independent Gotoh implementation (see tests).
- **Stop codon `*`:** kept as a residue and scored with the matrix (−4 against letters, +1 against `*`).

## Ranking and output
- Output is tab-separated with a header `rank  id  score`, then the best `TOP` database sequences. If the database has fewer than `TOP` sequences, all are printed.
- Ranking is by score, highest first. Ties keep database file order.
- Every database sequence is ranked, including those scoring 0. There is no minimum-score cut-off.
- `id` is the first whitespace-separated word after `>`. The rest of the header is ignored.
- The example in `example/` reproduces exactly (62 and 17).

## Query
- The request says "my protein", so a single sequence is expected. If the query file has several records, only the first is used and a note is printed to stderr.

## Damaged input (stop, exit status 1, nothing on stdout)
- Missing or unreadable file, or an empty query or database file.
- Non-ASCII bytes.
- Sequence lines before the first `>` header.
- A header with no id after `>`.
- A record with no residues (after removing gap characters).
- A character in a sequence that is not a letter, `*`, `-`, `.`, or whitespace (e.g. digits, `@`).
- A damaged matrix file (wrong shape, bad values, not symmetric).
- A `TOP` that is not a whole number ≥ 1 is a usage error (exit status 2).

## Unusual but valid (carry on, note on stderr)
- Windows line endings (CRLF) and blank lines.
- Lower-case residues, converted to upper case.
- Letters the matrix does not have (U, O, J) are scored as X (unknown residue).
- Internal spaces or tabs inside sequence lines are removed.
- `-` and `.` (alignment gap characters) are removed from sequences.
- Repeated ids in the database: all records are kept.
- A multi-record query (see above).
- A `*` inside a sequence (see above).
