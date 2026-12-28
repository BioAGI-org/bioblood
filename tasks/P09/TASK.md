# Remove duplicate sequences

    ./run sequences.fasta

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

- **R1.** Allowed letters are A, C, G, T and the ambiguity codes R, Y, S, W, K, M, B, D, H, V and N. Refuse anything else.
- **R2.** Two records are duplicates if their sequences are equal, or if one is the reverse complement of the other. Ambiguity codes complement too: R-Y, K-M, B-V, D-H, and S, W and N are their own.
- **R3.** Letters must be equal to match. N does not match A.
- **R4.** For each group of duplicates print one FASTA record, in the order the groups first appear: `>`, the id of the first record, a space, `size=` and the number of records in the group.
- **R5.** Print the sequence of the first record as it was given, in upper case, with 60 letters to a line. The last line may be shorter. Leave no blank lines.

## Example

The folder `example/` has input files, the command (`command.txt`) and the right output (`expected.txt`).
