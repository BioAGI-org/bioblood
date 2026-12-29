# Assumptions and decisions

The request left the following open. Each choice below is what `app.py` does.

## Usage

- `./run READS.fastq MIN_QUALITY MIN_LENGTH`. Exactly three arguments.
- `MIN_QUALITY` must be a whole number from 0 to 93. `MIN_LENGTH` must be 0 or more.
  Bad arguments print an error and exit with status 2.
- A missing or unreadable file prints an error and exits with status 1.
- Input may be plain text or gzip (`.gz` extension). Nothing else is supported.

## Quality encoding

- Qualities are Phred+33 (the standard Sanger/Illumina 1.8+ encoding).
- A Phred+64 file would parse, but its qualities would be wrong. If every quality
  value in the file is Q31 or higher, a warning is printed to suggest checking the encoding.

## Trimming

- Bases are trimmed from the 3' end only, one base at a time, while the quality is
  below `MIN_QUALITY`. Trimming stops at the first base at or above the threshold.
- Low-quality bases in the middle of a read are not removed.
- Trimming is not a sliding window. A single high-quality base stops it.

## Filtering

- A read is kept if its trimmed length is at least `MIN_LENGTH` and at least 1.
  Empty reads are never kept, even when `MIN_LENGTH` is 0.
- Filtering uses the trimmed length.

## Summary

Output goes to stdout, one `key<TAB>value` line per item, in this order:

- `reads_in`: all reads in the file, before trimming.
- `reads_kept`: reads kept after trimming and filtering.
- `bases_in`: all bases in the file, before trimming.
- `bases_kept`: bases in the kept reads, after trimming.
- `mean_quality`: mean Phred quality over all bases of the kept reads. This is base-weighted,
  not the mean of per-read averages. Two decimal places. `NA` if no bases were kept.
- `gc_percent`: G+C as a percentage of the A, C, G and T bases in the kept reads. Case-insensitive.
  N and other ambiguity codes are left out of the denominator. This matches
  biop-ai's `gc_fraction(..., ambiguous="remove")`. Two decimal places. `NA` if there are no A/C/G/T bases.
- The example in `example/` matches this output exactly.
- No trimmed FASTQ file is written. The request asked for a summary only.
  Writing one would be a small addition, if wanted.

## What counts as damaged (stops, exit 1, no summary on stdout)

- A header line that does not start with `@`.
- A missing or malformed `+` separator line.
- Sequence and quality lines of different lengths.
- A sequence containing a non-letter character.
- A quality character outside `!` (Q0) to `~` (Q93).
- The file ends in the middle of a record (truncated).
- A blank line inside a record.

## What is reported as odd (warnings on stderr, processing continues)

- Lower-case bases (accepted and folded to upper case).
- N bases, and other ambiguity codes (IUPAC letters other than ACGTN).
- Empty reads (sequence length 0).
- Reads with an empty name.
- A `+` line that repeats a name different from the header.
- Duplicate read names. This keeps a set of all names in memory, which is fine for typical files.
- Windows (CRLF) line endings. These are accepted.
- Blank lines between records. These are ignored.
- All quality values Q31 or higher (possible Phred+64).
- An empty file. It gives zero counts and `NA` values.

## Other

- The program uses only the standard library. It does not import biop-ai.
  biop-ai's `gc_fraction` is used only in the tests, as an independent cross-check.
- Speed: about 7 seconds for 200,000 reads of 150 bp (30 Mbases) on this machine.
  Memory use is low, apart from the set of read names.
