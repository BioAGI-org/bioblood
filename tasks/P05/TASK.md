# Describe mutations in a gene

    ./run reference.fasta sample.fasta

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

- **R1.** Each file has exactly one record, a complete coding sequence, with letters A, C, G and T. Refuse anything else.
- **R2.** Refuse the reference unless its length divides by 3, it begins with `ATG`, it ends with a stop codon (`TAA`, `TAG`, `TGA`) and it has no other stop codon in frame.
- **R3.** Refuse the sample unless it is as long as the reference. It may have any codons.
- **R4.** Print a header line `codon reference sample change effect`, tab separated, then a line for each codon that differs, in order. `codon` counts from 1. `reference` and `sample` are the codons.
- **R5.** `change` is the reference amino acid, the codon number and the sample amino acid, such as `R175H`. Use the standard genetic code, with `*` for a stop.
- **R6.** `effect` is the first of these that fits: `start_lost` if codon 1 differs; `synonymous` if the amino acids are the same; `nonsense` if the sample has a stop; `stop_lost` if the reference has a stop; otherwise `missense`.
- **R7.** Report every changed codon, including those after a new stop.

## Example

The folder `example/` has input files, the command (`command.txt`) and the right output (`expected.txt`).
