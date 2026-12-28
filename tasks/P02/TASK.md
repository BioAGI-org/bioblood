# Find open reading frames

    ./run genome.fasta MIN_LENGTH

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

- **R1.** Allowed letters are A, C, G, T and N. `MIN_LENGTH` is a whole number of 1 or more. Refuse anything else.
- **R2.** Search all six reading frames: three forward, and three on the reverse complement.
- **R3.** An open reading frame runs from an `ATG` to the next stop codon (`TAA`, `TAG`, `TGA`) in the same frame. If several `ATG`s lead to the same stop, use only the first of them after the previous stop. One with no stop before the end of the sequence does not count.
- **R4.** A codon containing N is `X` in the protein. It is neither a start nor a stop.
- **R5.** Report those whose protein, without the stop, has at least `MIN_LENGTH` letters.
- **R6.** Print a header line `id strand start end length protein`, tab separated, then a line for each. `strand` is `+` or `-`. `start` and `end` are positions on the forward sequence, counting from 1, with `start` less than `end`, and include the stop codon. `length` is the number of letters in the protein. Leave the stop out of `protein`.
- **R7.** Order: records as in the file, then by `start`, then `end`, then `+` before `-`.
- **R8.** Use the standard genetic code. If nothing is found, print only the header.

## Example

The folder `example/` has input files, the command (`command.txt`) and the right output (`expected.txt`).
