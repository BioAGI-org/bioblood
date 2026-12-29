# Assumptions and decisions

The request left these open. This is what the program does and why.

## Input
- FASTQ with Phred+33 qualities (the standard Illumina 1.8+ encoding, and the encoding used by the example). Phred+64 files are not handled; they would show as damaged or as very low quality.
- Plain or gzipped (`.gz`) files are accepted.
- Four-line records: `@name`, sequence, `+` (anything after `+` is ignored), quality.

## What counts as damage (stop, exit 1, no summary, no output file)
- Missing `@` or `+` line, or the file ends partway through a record (truncated).
- Sequence length differs from quality length.
- Sequence containing non-letter characters, or quality containing characters outside ASCII 33–126.
- A blank line followed by more data.
- Non-ASCII bytes, or a corrupt or truncated gzip stream.

## What counts as unusual but valid (processed; a note is printed to stderr)
- Zero-length reads (kept with length 0 if MIN_LENGTH is 0; otherwise discarded).
- Lowercase bases (kept as they are).
- Ambiguity codes other than N (for example R, Y); they count as bases, not as GC or AT.
- CRLF line endings (written back with LF).
- Trailing blank lines at end of file.
- Empty file (reported as zero reads, with `NA` for the averages).
- Reads with an empty name (`@` alone).

## Trimming and filtering
- Trimming is from the 3' end only: remove bases from the end while their quality is below MIN_QUALITY. Low-quality bases in the middle of a read are kept.
- A read is kept if its trimmed length is at least MIN_LENGTH. Reads are discarded only after trimming.
- MIN_QUALITY and MIN_LENGTH must be non-negative whole numbers, otherwise exit 2 with usage text.

## Summary (stdout, tab-separated, same keys as the example)
- `reads_in`, `bases_in`: counts over the whole input, before trimming.
- `reads_kept`, `bases_kept`: counts after trimming and filtering. Bases here are the bases in the kept (trimmed) reads.
- `mean_quality`: mean Phred score over all bases of the kept reads, two decimals. This matches the example (533/14 = 38.07).
- `gc_percent`: GC bases divided by A+C+G+T bases in the kept reads, as a percentage. N and ambiguity codes are excluded from the denominator. The example gives 50.00 either way. If there are no A/C/G/T bases, the value is `NA`.
- If there are no kept bases, `mean_quality` is `NA`.

## Output file
- The kept reads are written to `<input without .gz/.fastq/.fq>.trimmed.fastq` in the same folder as the input. The example's expected output does not mention this file, so the request's wording ("clean up my reads") is taken to mean they should be saved. If the scientist only wanted the summary, the file can simply be ignored.
- It is written as plain text, not gzipped, and it is written to a `.tmp` file first and renamed on success. It is removed if the input is damaged.
- An existing file with the same name is overwritten without warning.

## Not done
- No paired-end handling, no adapter trimming, no sliding-window quality trimming, and no Phred+64 support.
- Biopython is not used; the parser is written in the standard library so that the damage checks are exact.
