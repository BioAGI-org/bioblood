# Find the proteins most like yours

    ./run query.fasta database.fasta TOP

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

- **R1.** Both files are FASTA. The query file must have exactly one record. `TOP` is a whole number of 1 or more. Refuse anything else.
- **R2.** Allowed letters are the 24 in the first row of `blosum62.txt` (given), and U and O, which score as X.
- **R3.** The score of the query with a database protein is the best local alignment score (Smith-Waterman), using BLOSUM62. A gap costs 11 for its first letter and 1 for each letter after that.
- **R4.** Print a header line `rank id score`, tab separated, then a line for each hit, best first. Equal scores keep the order of the database file. `rank` counts from 1.
- **R5.** Leave out proteins that score 0, and print at most `TOP` hits. If there are none, print only the header.
- **R6.** Scores are whole numbers and must be exact, however large.
- **R7.** A query of 400 letters against 50 proteins of 400 letters must finish in 20 seconds.

## Example

The folder `example/` has input files, the command (`command.txt`) and the right output (`expected.txt`).
