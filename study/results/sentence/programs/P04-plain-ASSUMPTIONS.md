# Assumptions and decisions

The request left these open. This is what I chose.

## Scoring
- **Algorithm:** Smith-Waterman local alignment, score only (no alignment is printed).
- **Matrix:** BLOSUM62, read from `blosum62.txt` in this folder.
- **Gaps (affine):** the first gap letter costs 11; each further letter in the same gap costs 1.
  A gap of length n scores `-(11 + (n-1)*1)`. This is checked against a plain-Python reference
  implementation in `tests/test_app.py`.
- **Scores are integers**, since the matrix is integer-valued.

## Input
- **Query:** the FASTA file must contain exactly one record. If it has zero or several, the
  program stops with an error rather than guessing which one to use.
- **Database:** any number of FASTA records, read one at a time (so the whole file is not loaded
  into memory).
- **Sequence letters:** input is uppercased. Alignment gap characters `-` and `.` are removed.
  Letters the matrix does not know (for example U, O, J) become X. `*` is kept, as the matrix has a row for it.
- **Empty sequences** (after cleaning) score 0.
- **ID:** the first word of the FASTA header (Biopython's `record.id`).

## Output
- Tab-separated, with a header line `rank  id  score`, as in `example/expected.txt`.
- Hits are sorted by score, highest first. Ties keep database file order.
- **TOP** must be a whole number of at least 1. If TOP is larger than the database,
  every record is listed.
- Records scoring 0 are listed too, at the bottom, if they are within TOP.
  They are not dropped.

## Errors
- Missing or unreadable files, or a bad TOP, print a message to stderr and exit non-zero.

## Libraries
- Biopython (biop-ai) `PairwiseAligner` in local mode does the scoring. Its gap settings are
  `open_gap_score=-11` and `extend_gap_score=-1`, which gives the convention above.
  Changing the open value to 12 changes the score of a test case from 99 to 98, so the test would catch it.
