# Assumptions

The request left these open. Each is what the program does now.

1. **Input format.** The reads are FASTQ with Phred+33 quality encoding (the
   standard Illumina/modern format, as in the example where `!` = Q0 and `I` = Q40).
2. **Trimming.** Trimming only happens at the 3' (right) end. The read is cut
   after its last base with quality >= MIN_QUALITY. Low-quality bases in the
   middle of a read are kept. (No sliding window.)
3. **Length filter.** It is applied after trimming. A read is kept only if its
   trimmed length is >= MIN_LENGTH. A read trimmed to zero bases is always
   dropped, even if MIN_LENGTH is 0.
4. **Counts.** `reads_in` and `bases_in` count the input before trimming.
   `reads_kept` and `bases_kept` count the reads and bases that survive.
5. **Mean quality.** Average Phred score over every base in the kept reads
   (sum of qualities / kept bases), not an average of per-read means.
6. **GC content.** Percent of G and C among the A, C, G and T bases in the kept
   reads. Ambiguous bases (N and others) and lowercase letters are handled as
   follows: lowercase is upper-cased, and N and other codes are left out of the
   denominator. The example has no N in kept reads, so it does not decide this.
7. **Empty result.** If no bases are kept, `mean_quality` and `gc_percent` print
   `NA` rather than 0 or an error.
8. **Output.** The summary goes to stdout as tab-separated `name<TAB>value`
   lines, in the same order and format as `example/expected.txt`, with 2 decimals.
   The request did not mention the trimmed reads, so the program also writes them
   to `READS.trimmed.fastq` in the same folder as the input (e.g.
   `example/reads.trimmed.fastq`). If the scientist does not want this file, it
   is one line to remove.
9. **Arguments.** MIN_QUALITY and MIN_LENGTH must be whole numbers. Wrong
   arguments exit with code 2. A missing file or a file that does not parse as
   FASTQ exits with code 1 and a message on stderr.
10. **Compression.** Gzipped input (`.fastq.gz`) is not supported.
