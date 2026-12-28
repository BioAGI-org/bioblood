# Count codon usage

    ./run genes.fasta TABLE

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

- **R1.** Allowed letters are A, C, G, T, U and N. U means T. `TABLE` is 1, 2 or 11. Refuse anything else, and any sequence whose length does not divide by 3.
- **R2.** Count every codon in every record, reading from the first letter. Skip codons containing N.
- **R3.** Print a header line `codon amino count fraction`, tab separated, then all 64 codons in alphabetical order, written with T.
- **R4.** `amino` is the amino acid in the chosen NCBI table, or `*` for a stop.
- **R5.** `fraction` is this codon's share of the count for its amino acid (or for `*`), with 4 decimals, or `NA` if that count is 0.
- **R6.** The tables, with codons in the order TTT, TTC, TTA, TTG, TCT, ... GGG (each position runs T, C, A, G):
   - 1 and 11: `FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG`
   - 2: `FFLLSSSSYY**CCWWLLLLPPPPHHQQRRRRIIMMTTTTNNKKSS**VVVVAAAADDEEGGGG`

## Example

The folder `example/` has input files, the command (`command.txt`) and the right output (`expected.txt`).
