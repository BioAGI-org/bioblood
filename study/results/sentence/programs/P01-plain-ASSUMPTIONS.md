# Assumptions and decisions

The request left the following open. Each entry is what the program does now.

## Input
- **Format:** FASTQ with Phred+33 qualities (the standard Sanger/Illumina 1.8+ encoding). Plain text only; gzip is not handled.
- **Malformed or unreadable input:** error message on stderr, exit status 1. Nothing is printed to stdout.
- **Windows line endings (CRLF):** accepted.

## Trimming
- **Direction:** bases are removed from the 3' (right) end only.
- **Rule:** starting at the end, bases are removed while their quality is below MIN_QUALITY. Trimming stops at the first base that meets the threshold.
- **Internal bases:** low-quality bases inside a read are kept. There is no sliding window and no N-based trimming.
- **Threshold is inclusive:** a base with quality equal to MIN_QUALITY is kept. The example confirms this for the trailing bases only; it does not settle the boundary.
- **Adapters:** not removed.

## Filtering
- **Length threshold is inclusive:** a trimmed read is kept when its length is at least MIN_LENGTH.
- **Empty reads:** when MIN_LENGTH is 0, a read trimmed to zero bases is still kept. It adds 0 to bases_kept.
- **Paired reads:** not handled. Each file is treated as a single set of reads.

## Summary fields (in the order of the example)
- **reads_in / bases_in:** all records and all bases in the input, before trimming.
- **reads_kept:** reads that passed the length filter.
- **bases_kept:** bases in the kept reads, after trimming.
- **mean_quality:** arithmetic mean of the Phred scores of the kept bases, counted per base (not per read). Shown to 2 decimal places. This is a Phred mean, not a mean error rate.
- **gc_percent:** (G + C) / all kept bases x 100, shown to 2 decimal places. Case-insensitive. N counts in the denominator as a non-GC base. Reads with N are not dropped because of N.
- **No kept bases:** mean_quality and gc_percent are printed as `NA`, since there is nothing to average. The request did not say what to show in this case.

## Command line
- MIN_QUALITY and MIN_LENGTH must be whole numbers, 0 or more. Otherwise the program prints usage and exits with status 2.
- Output goes to stdout only, as tab-separated `name<TAB>value` lines. Nothing is written to disk.
- Numbers are formatted with Python's `.2f`, which rounds the binary value (half cases can round either way).
