# Assumptions and decisions

The request left these open. This is what the program does for each.

1. **Barcode file format.** One sample per line: sample name, a tab, then the barcode. No header line. Blank lines are skipped. Barcodes are upper-cased. Only A, C, G, T and N are allowed; anything else is an error.
2. **Barcode position.** The barcode is the first bases of each read. Only substitutions are counted as mismatches. Insertions and deletions are not handled.
3. **Barcode lengths can differ** between samples. Each sample is compared over its own barcode length.
4. **Mismatch counting.** For each sample, count the positions where the read differs from the barcode. Bases after the barcode are ignored.
5. **Assignment rule.** The sample with the fewest mismatches wins, if that number is at most MAX_MISMATCHES.
   - Exactly one best sample: the read is assigned to it.
   - Two or more samples tied for the best count: the read is **ambiguous**.
   - Best count above MAX_MISMATCHES, or the read is shorter than every barcode: the read is **unassigned**.
6. **Bases column.** For an assigned read, bases = read length minus that sample's barcode length (the barcode is removed). For ambiguous and unassigned reads, bases = the full read length, because nothing was removed. The example output agrees with this.
7. **Output.** A tab-separated table to standard output with a header line. Rows: each sample in barcode-file order, then `ambiguous`, then `unassigned`. Counts are reads and bases. This matches `example/expected.txt` exactly.
8. **Sample names.** Must be unique. The names `ambiguous` and `unassigned` are reserved; using either is an error.
9. **Duplicate barcode sequences** in two samples are not rejected. Every read matching that barcode becomes ambiguous.
10. **MAX_MISMATCHES** must be a whole number, 0 or more. Otherwise the program exits with status 2 and a message.
11. **Input files.** FASTQ, plain or gzipped (a name ending in `.gz`). Parsed with Biopython (`Bio.SeqIO`).
12. **Errors.** Missing files, bad FASTQ, and bad barcode lines print a message to standard error and exit with status 1. Wrong number of arguments exits with status 2.
13. **Not done.** No per-sample output files, no quality-score filtering, no trimming of the barcode from the output reads.
