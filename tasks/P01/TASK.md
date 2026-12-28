# Trim and summarise sequencing reads

    ./run reads.fastq MIN_QUALITY MIN_LENGTH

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

- **R1.** `MIN_QUALITY` is a whole number from 0 to 93 and `MIN_LENGTH` a whole number of 1 or more. Refuse anything else.
- **R2.** Trim each read: remove letters from its end while the last one has a quality below `MIN_QUALITY`. Stop at the first that does not. Do not trim the start.
- **R3.** After trimming, drop reads shorter than `MIN_LENGTH`.
- **R4.** Print six lines, each a name and a value, in this order: `reads_in`, `reads_kept`, `bases_in`, `bases_kept`, `mean_quality`, `gc_percent`.
- **R5.** `mean_quality` is the mean over every kept base, with 2 decimals.
- **R6.** `gc_percent` is 100 x (G + C) / (A + C + G + T) over kept bases, with 2 decimals. N is left out of both parts.
- **R7.** If there is nothing to divide by, print `NA` for that value.

## Example

The folder `example/` has input files, the command (`command.txt`) and the right output (`expected.txt`).
