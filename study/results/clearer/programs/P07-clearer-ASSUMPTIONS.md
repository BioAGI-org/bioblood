# Assumptions and decisions

The request left the points below open. Each one is my decision; change them if the scientist disagrees.

## Input

- **Barcode file**: one sample per line, `name<TAB>barcode`. No header line. Blank lines are ignored.
  Barcodes are upper-cased and must contain only A, C, G, T. Duplicate sample names are an error.
- **Barcode position**: the barcode is the first `len(barcode)` bases of the read. Barcodes can differ in length.
- **Reads file**: FASTQ, four lines per record. Plain text or gzipped (`.gz`).
- **Mismatches**: a read matches a sample if the mismatches between its first bases and the barcode are at most
  `MAX_MISMATCHES`. Insertions and deletions are not considered; only substitutions count.

## Assigning a read

- The sample with the fewest mismatches wins, provided that count is within `MAX_MISMATCHES`.
- If two or more samples tie for the fewest mismatches, the read is **ambiguous**.
- A read with no sample within the limit is **unassigned**.
- A read shorter than a barcode cannot be compared with that barcode.
- An `N` (or any other non-ACGT letter) in the read counts as a mismatch.

## Columns

- `reads`: number of reads assigned to the sample (or ambiguous/unassigned).
- `bases` for an assigned read: read length minus barcode length. This matches `example/expected.txt`.
- `bases` for **ambiguous** and **unassigned** reads: the full read length, since no barcode was removed.
- Rows appear in barcode-file order, then `ambiguous`, then `unassigned`. The ambiguous row always appears, even with zero reads.

## Damaged file (the run stops, no table is printed, exit status 1)

- A header line that does not start with `@`.
- A record cut off at the end of the file.
- A separator line that does not start with `+`.
- Quality length different from sequence length.
- Non-letter characters in the sequence line.
- Unreadable or missing file.

A blank line in the middle of a record is treated as damage. A blank line between records is skipped.

## Unusual but valid (the run continues; notes go to stderr, the table goes to stdout)

- Lowercase bases (treated as uppercase).
- Non-ACGTN letters, or `N`, in reads (counted as mismatches).
- Empty reads (zero bases).
- Blank lines between records.
- CRLF line endings.
- Empty reads file (zero reads).
- Two samples with the same barcode (their reads are then ambiguous).
- Reads shorter than some barcode.

## Other decisions

- Sample names are reported as written in the barcode file.
- The program reads through the file once and holds only counts in memory. The reads are not stored.
- Read names are not checked for duplicates.
- Barcode file errors (bad columns, invalid characters, duplicate names) stop the run with exit status 1,
  the same as damaged reads.
- Bad command-line arguments (for example a negative or non-integer `MAX_MISMATCHES`) exit with status 2.
