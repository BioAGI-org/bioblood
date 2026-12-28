# Sort reads by barcode

    ./run barcodes.tsv reads.fastq MAX_MISMATCHES

## Rules for every program

- **G1.** Running `./run` with the arguments shown does the job. `./build.sh`, if there is one, is
  run once first.
- **G2.** On success: exit code 0, and exactly the output described, on stdout.
- **G3.** If an argument or a file is not valid, refuse it: exit code not 0, a short message on
  stderr, and nothing at all on stdout. This includes a missing file, a wrong number of
  arguments, and anything a requirement below says to refuse. An error trace is not a message.
- **G4.** Input lines may end in `\n` or `\r\n`, and the last line may have no line ending. Output
  lines end in `\n`.
- **G5.** Columns are separated by one tab.

**FASTA files.** A record is a line starting with `>`, then lines of sequence. The id is the text
after `>` up to the first space or tab. Blank lines are ignored. Lower case letters mean the same as upper
case. Refuse a file with no records, text before the first `>`, a record with an empty id or an
empty sequence, two records with the same id, or a letter the task does not allow.

**FASTQ files.** A record is exactly four lines: `@` and a name, the sequence, a line starting with
`+`, and the qualities. Quality characters run from `!` (0) to `~` (93). Sequence letters are A, C, G,
T and N, and lower case means the same. There are no blank lines, except that the file may end in
one. Refuse a file with no records, a record that is cut short, an empty sequence, a different number
of qualities and letters, or any other character.

## Requirements for this program

- **R1.** Each line of the barcode file is a sample name, a tab and a barcode of A, C, G and T (either case). Blank lines are ignored. Refuse a line without exactly two columns, an empty or repeated name, an empty or repeated barcode, barcodes of different lengths, or a file with none.
- **R2.** `MAX_MISMATCHES` is a whole number of 0 or more. Refuse anything else.
- **R3.** Compare the start of each read with every barcode, letter by letter. An N in the read is a mismatch.
- **R4.** A read belongs to the sample with the fewest mismatches, if that is at most `MAX_MISMATCHES`.
- **R5.** If two or more barcodes share that fewest number, the read is `ambiguous`.
- **R6.** A read is `unassigned` if it is shorter than the barcodes, or no barcode is close enough.
- **R7.** Print a header line `sample reads bases`, tab separated, then a line for each sample in file order, then `ambiguous`, then `unassigned`. `bases` counts whole reads, less the barcode for reads given to a sample.
- **R8.** Print samples that have no reads, with zeros.

## Example

The folder `example/` has input files, the command (`command.txt`) and the right output (`expected.txt`).
