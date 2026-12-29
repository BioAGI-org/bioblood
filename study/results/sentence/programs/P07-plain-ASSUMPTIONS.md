# Assumptions

The request left these open. This is what the program does and why.

## Inputs

- **Barcodes file**: one sample per line, `sample<TAB>barcode`. No header row.
  Blank lines and lines starting with `#` are skipped. Barcodes are upper-cased.
  Duplicate sample names are an error. An empty file is an error.
- **Reads file**: FASTQ. Gzipped files (`.gz`) are read directly.
- **Barcode position**: the barcode is the first bases of the read (5' end).
  Only the start of the read is compared. The rest is ignored for matching.
- **Mismatches**: only substitutions count (Hamming distance). Insertions and
  deletions in the barcode are not allowed for. `N` or any other non-ACGT base
  in the read is a mismatch.
- **MAX_MISMATCHES**: a read matches a barcode when its mismatch count is `<=`
  this value. Must be 0 or more.

## Classification

- For each read, count mismatches against every barcode.
- If the smallest count is above MAX_MISMATCHES, the read is **unassigned**.
- If two or more barcodes tie for the smallest count, the read is **ambiguous**.
  I chose not to guess between ties.
- Otherwise the read is counted for the single barcode with the smallest count.
  Assignment is by best match, not by first match in the file.
- A read shorter than a barcode: the missing bases count as mismatches.
- If two samples have identical barcodes, every read with that barcode is
  ambiguous. I did not treat this as an error.
- Barcodes of different lengths are allowed. Each barcode is compared over its
  own length.

## Counts

- **reads**: number of reads in the category.
- **bases**: for an assigned read, the read length minus the length of its
  barcode (the bases after the barcode). For an unassigned or ambiguous read,
  the full read length. This matches `example/expected.txt`.
- The bases for an assigned read are never negative (a read shorter than its
  barcode gives 0).
- Every sample from the barcodes file gets a row, even with zero reads. The
  `ambiguous` and `unassigned` rows always appear, after the samples.
- Rows are in barcodes-file order. The total of `reads` across all rows equals
  the number of reads in the FASTQ.

## Output

- Printed to stdout as tab-separated text with the header `sample	reads	bases`.
- Errors go to stderr with exit code 1. Bad arguments give exit code 2 (argparse).
- Nothing is written to disk.

## Not done

- No quality-score filtering and no trimming of the barcode from the output reads.
- No reverse-complement matching.
- Not tuned for memory: reads are streamed one at a time, so memory stays low.
