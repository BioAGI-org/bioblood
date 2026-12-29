# Assumptions and decisions

The request left the points below open. Each one is my choice. Change `app.py` if the scientist wants otherwise.

## Inputs

- **Barcodes file**: one sample per line, `name<TAB>barcode`, no header line. The barcode is
  uppercased. It must be non-empty and contain only A, C, G, T.
- **Reads file**: plain-text FASTQ, four lines per record. Gzipped files are not supported.
- **Read name**: the first word after `@` in the header. Used only for warnings.
- **Sequence characters**: A, C, G, T, N are valid, in either case. Any other character is damage.
- **N bases**: an N counts as a mismatch against the barcode.
- **Line endings**: CRLF is accepted, with one warning.

## Matching rule

- A barcode is compared with the first bases of the read, over the barcode's own length.
  Only substitutions count (Hamming distance). Insertions and deletions are not considered.
- A read goes to the barcode with the fewest mismatches, if that is at most `MAX_MISMATCHES`.
- If two or more barcodes tie for the fewest mismatches, the read is **ambiguous**.
- If no barcode is within the limit, or the read is shorter than the barcode, the read is **unassigned**.
- `MAX_MISMATCHES` must be an integer of 0 or more.

## Counts and output

- `reads` is the number of reads in each row. `bases` is the total bases in those reads.
- For an assigned read, `bases` counts the read length minus the barcode length. The barcode is
  not counted. I inferred this from `example/expected.txt`, which the example matches.
- For ambiguous and unassigned reads, `bases` is the full read length. The example also matches this.
- Output is a TSV on stdout. Rows are the samples in barcodes-file order, then `ambiguous`,
  then `unassigned`. The `ambiguous` and `unassigned` rows are always printed, even when zero.
- Reads are not written out anywhere. Only the table is produced.

## Damaged input: stop

The program stops and writes **no table** if it finds any of these in the reads file. It prints the
line number on stderr and exits with status 2.

- A record with fewer than four lines (truncated file).
- A header line that does not start with `@`, or a `+` line that does not start with `+`.
- Sequence and quality lines of different lengths.
- Any sequence character other than A, C, G, T, N (either case).
- Quality characters outside the printable range (ASCII 33 to 126).

The program also stops on a barcodes file that is malformed. The causes are a line that does not
have exactly two tab-separated fields, a duplicate sample name, a reserved name (`ambiguous` or
`unassigned`), a barcode with invalid characters, or no barcodes at all. A missing file or a non-UTF-8
file also stops the run. Usage errors, such as a missing argument or a negative number, exit with status 2 as well.

## Odd input: warn and carry on

Warnings go to stderr. The first five of each kind are printed, and the total is printed at the end.

- Blank lines at the end of the reads file (ignored). Blank lines elsewhere are damage.
- An empty reads file, which gives a table of zeros.
- CRLF line endings.
- Lowercase bases.
- A `+` line that repeats a name different from the header.
- A possible duplicate read name. This uses a hash of the name, so a false alarm is possible but unlikely.
- An empty read name.
- A read shorter than the longest barcode.
- An N in the barcode region of a read.
- Barcodes of different lengths.
- Two barcodes within `2 × MAX_MISMATCHES` of each other. Reads near both are ambiguous. A
  duplicate barcode is one case of this.
- `MAX_MISMATCHES` at least as large as the shortest barcode, so most reads match several samples.
- More than half the reads unassigned.
