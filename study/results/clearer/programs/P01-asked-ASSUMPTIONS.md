# Assumptions and decisions

The request left the following open. Each entry says what the program does.

## Input
- **Format:** FASTQ with Phred+33 qualities (the Sanger / Illumina 1.8+ encoding). Each record is four lines.
- **Compression:** a file whose name ends in `.gz` is read as gzip. Any other file is read as plain text.
- **Line endings:** both LF and CRLF are accepted.
- **Blank lines:** allowed only after the last record. A blank line anywhere else means the file is damaged.
- **Lowercase bases:** accepted. They are counted as the same bases as uppercase.
- **Non-standard bases:** IUPAC codes such as R and Y are accepted. They are reported as a warning, not an error.

## "Damaged" (the program stops)
The program stops, prints nothing to stdout, and exits with status 2 if any of these hold:
- A record is incomplete, for example the file ends mid-record.
- A header line does not start with `@`.
- A separator line does not start with `+`.
- The sequence length differs from the quality length.
- The sequence contains a character that is not a letter.
- A quality character is outside `!` to `~` (ASCII 33 to 126).
- A gzip file is truncated or corrupt.

No cleaned-reads file is left behind when the input is damaged.

## Trimming and filtering
- **Trimming:** bases are removed from the 3' end while their quality is below `MIN_QUALITY`. Trimming stops at the first base whose quality is `MIN_QUALITY` or higher. Low-quality bases in the middle of a read are kept. There is no sliding window.
- **Filtering:** a read is kept if its length after trimming is at least `MIN_LENGTH`. A read that is empty before trimming is counted in `reads_in` and is discarded unless `MIN_LENGTH` is 0.
- **Zero values:** `MIN_QUALITY` 0 means no trimming. `MIN_LENGTH` 0 keeps every read.

## Summary values (stdout, tab-separated)
- **reads_in:** every record in the file, including empty reads.
- **reads_kept:** records that survive trimming and filtering.
- **bases_in:** total bases before trimming.
- **bases_kept:** total bases in kept reads after trimming.
- **mean_quality:** the mean Phred score over all kept bases. This is a base-weighted mean, not the mean of per-read means. It is printed to 2 decimals.
- **gc_percent:** 100 × (G + C) / kept bases, case-insensitive. N and other symbols count in the denominator. It is printed to 2 decimals.
- **NA:** if no bases are kept, `mean_quality` and `gc_percent` are printed as `NA`, because they are undefined.

The output format matches `example/expected.txt` exactly. The example is reproduced byte for byte.

## Cleaned reads
- The request did not say where the cleaned reads should go. The program writes them to `<name>.trimmed.fastq` in the same folder as the input. For `reads.fastq.gz` the name is `reads.trimmed.fastq`.
- An existing file with that name is overwritten without asking.
- Cleaned records keep the original header line, with `+` as the separator line and no repeated name.

## Warnings and notes (stderr only)
Stderr never affects the summary on stdout. The program warns about:
- an empty file, which gives zero counts and `NA` values;
- duplicate read names, counted as extra occurrences;
- a header that is just `@`, with no name;
- a `+` line whose text differs from the header;
- N bases, lowercase bases, or other IUPAC codes in kept reads;
- quality scores above Q41 (`J`). These suggest the file may not be Phred+33, possibly Phred+64. This check is a heuristic. Phred+64 files whose scores fall in range are not detected.
- no reads surviving the filter.

A note also reports how many reads were discarded as too short.

## Other choices
- **Exit codes:** 0 on success, 1 for bad arguments, 2 for a damaged file.
- **Arguments:** `MIN_QUALITY` and `MIN_LENGTH` must be whole numbers, zero or more. A missing file is a usage error.
- **Libraries:** the program uses only the standard library. The request allowed biop-ai, but a hand-written parser was needed for exact damage detection and warnings. The example output is reproduced.
- **Performance:** about 8 seconds for 200,000 reads (20 MB) on this machine.
