# Assumptions and decisions

The request left these open. Each one is a choice I made; any of them can be changed.

## Input meaning

- **Barcode position**: the barcode is the first N bases of each read (5' end), compared
  letter by letter (Hamming distance). Nothing else is matched or trimmed. This is what the
  example shows (`ACGTGGGG` is `liver` with the barcode `ACGT` at the start).
- **`bases` column**: for an assigned read it is the read length minus the barcode length
  (the insert), which is what the example expects (`liver 1 4` for an 8-base read).
  For `unassigned` and `ambiguous` reads it is the full read length (example: `unassigned 1 6`).
- **Barcodes file**: two tab-separated columns, sample name then barcode, no header line.
  Barcodes are upper-cased. Barcodes may differ in length.
- **Barcode file errors** (stop, exit 1): wrong number of columns, a barcode with anything other
  than A/C/G/T, an empty or duplicate sample name, a duplicate barcode, a sample named
  `ambiguous` or `unassigned`, no barcodes at all. Blank lines are skipped.

## Mismatch rule

- A read is compared with each barcode (over the barcode's own length). The barcode with the
  **fewest** mismatches wins, provided that number is at most `MAX_MISMATCHES`.
- If two or more barcodes tie for the fewest mismatches, the read is `ambiguous`.
  Example: barcodes `ACGT` and `ACGA` with `MAX_MISMATCHES=1` — the read `ACGTTT` goes to
  `ACGT` (exact match), not to `ambiguous`. The more conservative alternative (count as
  ambiguous any read within the threshold of more than one barcode) is a one-line change in
  `assign()` in `app.py`.
- Reads shorter than a barcode cannot be compared, so they are `unassigned`.
- `N` (or any non-ACGT letter) in a read counts as a mismatch against the barcode.
  Lowercase bases are treated as uppercase.
- `MAX_MISMATCHES` must be a whole number, 0 or more.

## Damaged file (stop)

The reads file is treated as damaged, and the program stops with exit status 2, prints nothing
to stdout (no partial counts), and reports the line number, when:

- a record is cut off before its 4th line (truncated file),
- a header line does not start with `@`,
- a separator line does not start with `+`,
- the sequence contains anything other than letters,
- the quality line has a different length from the sequence,
- the quality line contains characters outside ASCII 33–126,
- a `.gz` file cannot be decompressed to the end.

## Odd but not fatal (counted, reported on stderr)

These do not stop the run. Each is counted and reported with its first line number:

- CRLF (Windows) line endings,
- blank lines outside records (skipped),
- lowercase bases,
- letters other than A/C/G/T (e.g. `N`),
- empty reads,
- records with no read name,
- read names repeated in the file (all copies are still counted),
- reads shorter than a barcode,
- `MAX_MISMATCHES` at least as long as a barcode (then that barcode no longer discriminates).

Odd-feature notes go to stderr; the table goes to stdout, so it can be redirected to a file.

## Other choices

- Input may be plain or gzipped (`.gz` by extension).
- Output rows: samples in barcode-file order, then `ambiguous`, then `unassigned`.
  The header line is `sample	reads	bases` (tab-separated).
- Exit status: 0 success, 1 bad command line or barcode file, 2 damaged reads file.
- Only the standard library is used. The request allows biop-ai; I did not need it, because
  the work is exact-match parsing and mismatch counting, and I wanted my own line numbers
  for damage messages (Biopython's FASTQ parser does not report these).
- Read names are kept in memory to detect repeats. For very large files this uses memory in
  proportion to the number of reads.
- Tests are in `tests/test_app.py` and run with `./python -m pytest`.
