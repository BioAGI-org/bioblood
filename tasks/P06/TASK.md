# Describe proteins

    ./run proteins.fasta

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

- **R1.** Allowed letters are the 20 standard amino acids. One `*` at the very end of a sequence is allowed and ignored. Refuse anything else, including a sequence that is only `*`.
- **R2.** Print a header line `id length weight gravy aromaticity extinction`, tab separated, then a line for each record in order.
- **R3.** `weight` is the sum of the weights below minus 18.0153 for each bond (length - 1), with 2 decimals.
- **R4.** `gravy` is the mean hydropathy, with 4 decimals. `aromaticity` is the share of F, W and Y, with 4 decimals.
- **R5.** `extinction` is 1490 for each Y, 5500 for each W and 125 for each pair of C. An odd C is left over and adds nothing.
- **R6.** A value that rounds to zero is printed without a minus sign.

| Letter | Weight | Hydropathy | | Letter | Weight | Hydropathy |
|---|---|---|---|---|---|---|
| A | 89.0932 | 1.8 | | M | 149.2113 | 1.9 |
| C | 121.1582 | 2.5 | | N | 132.1179 | -3.5 |
| D | 133.1027 | -3.5 | | P | 115.1305 | -1.6 |
| E | 147.1293 | -3.5 | | Q | 146.1445 | -3.5 |
| F | 165.1891 | 2.8 | | R | 174.201 | -4.5 |
| G | 75.0666 | -0.4 | | S | 105.0926 | -0.8 |
| H | 155.1546 | -3.2 | | T | 119.1192 | -0.7 |
| I | 131.1729 | 4.5 | | V | 117.1463 | 4.2 |
| K | 146.1876 | -3.9 | | W | 204.2252 | -0.9 |
| L | 131.1729 | 3.8 | | Y | 181.1885 | -1.3 |

## Example

The folder `example/` has input files, the command (`command.txt`) and the right output (`expected.txt`).
