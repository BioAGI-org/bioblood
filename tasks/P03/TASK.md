# Check PCR primers

    ./run primers.tsv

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

- **R1.** Each line of the file is a name, a tab and a sequence. Blank lines are ignored. Refuse a line without exactly two columns, an empty name, a repeated name, a sequence of fewer than 8 letters, letters other than A, C, G and T (either case), or a file with no primers.
- **R2.** Print a header line `name length gc_percent self_complementary tm`, tab separated, then a line for each primer in order.
- **R3.** `gc_percent` and `tm` have 2 decimals.
- **R4.** `self_complementary` is `yes` if the primer equals its own reverse complement, else `no`.
- **R5.** `tm` is in degrees Celsius: `1000 x H / (S + R x ln(K)) - 273.15`, with R = 1.987 and:
   - H and S are sums over each pair of neighbouring letters, from the table below.
   - For each end of the primer (first and last letter), add H 2.3 and S 4.1 if the letter is A or T, or H 0.1 and S -2.8 if it is G or C.
   - Salt: add to S the amount `0.368 x (length - 1) x ln(0.05)`.
   - K is `0.0000000125`. For a self-complementary primer, K is `0.000000025` and S also gets -1.4.
- **R6.** The table gives H then S. Pairs on one line are the same because they are reverse complements.

| Neighbours | H | S |
|---|---|---|
| AA, TT | -7.9 | -22.2 |
| AT | -7.2 | -20.4 |
| TA | -7.2 | -21.3 |
| CA, TG | -8.5 | -22.7 |
| GT, AC | -8.4 | -22.4 |
| CT, AG | -7.8 | -21.0 |
| GA, TC | -8.2 | -22.2 |
| CG | -10.6 | -27.2 |
| GC | -9.8 | -24.4 |
| GG, CC | -8.0 | -19.9 |

## Example

The folder `example/` has input files, the command (`command.txt`) and the right output (`expected.txt`).
