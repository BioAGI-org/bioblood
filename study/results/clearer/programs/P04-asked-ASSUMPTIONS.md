# Assumptions and decisions

The request left the points below open. Each one is my decision, not something the scientist confirmed.

## Scoring
- Local Smith-Waterman (score only, no alignment printed), scores from `blosum62.txt` in this folder.
- Gap open = -11 for the first gap letter, -1 for each further gap letter (Biopython `open_gap_score` / `extend_gap_score`). Checked against a hand-computed case and an independent pure-Python Gotoh implementation.
- Scores are raw integer alignment scores. No E-values, bit scores or length normalisation.

## Output
- `./run QUERY DATABASE TOP` prints a header `rank<TAB>id<TAB>score`, then up to TOP rows. Same format as `example/expected.txt`.
- Only sequences with score > 0 are listed, so fewer than TOP rows can appear. A score of 0 means no similarity at all.
- Ties are broken by database order (the earlier record comes first).
- `id` is the first word of the FASTA header; the rest of the header is ignored.
- Warnings go to stderr; stdout holds only the ranking.

## Arguments
- TOP must be a whole number of at least 1. Anything else is a usage error (exit 2, argparse's standard code).
- The query file must contain exactly one record. More than one is treated as damaged input (exit 3).

## What counts as "damaged" (stop, exit 3, no ranking printed)
- File missing or unreadable, contains NUL bytes, or is not plain ASCII.
- No `>` header before sequence data, or no records at all.
- A header with no identifier, or a record with no sequence (for example a truncated last record).
- Illegal characters in sequence lines: anything other than letters and `*`, including digits, `-` gap characters, and spaces or tabs inside a line.
- Corrupt matrix file (wrong shape, non-integer values, asymmetric).

## What counts as odd but usable (warn on stderr, continue)
- CRLF line endings; blank lines (ignored).
- Lower-case or mixed-case sequences: folded to upper case.
- A single trailing `*` (stop symbol): removed. `*` inside a sequence: kept, with a warning.
- Letters not in the BLOSUM62 table (J, U, O, and so on): mapped to X, with a warning.
- Duplicate identifiers, and different records with identical sequences: reported.
- No sequence with a positive score: reported.

## Resource limits
- The whole database is read into memory and validated before any scoring. A damaged file therefore produces no output at all, even if the damage is near the end. About 3000 sequences of 100–600 residues took about 4 seconds here.
