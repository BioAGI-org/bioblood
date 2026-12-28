# Cut DNA with an enzyme

    ./run sequences.fasta SITE OFFSET linear|circular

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

- **R1.** Allowed letters in the sequences and in `SITE` are A, C, G, T and the ambiguity codes R (AG), Y (CT), S (CG), W (AT), K (GT), M (AC), B (CGT), D (AGT), H (ACT), V (ACG) and N (ACGT), in either case. `SITE` has at least one letter. `OFFSET` is a whole number from 0 to the length of `SITE`. The last argument is `linear` or `circular`. Refuse anything else.
- **R2.** The enzyme finds `SITE` on the forward strand only. A letter in the sequence matches a letter of the site if everything it could stand for is allowed by the site: A matches R, and R matches N, but N does not match R.
- **R3.** Count every place that matches, including overlapping ones. On a circular sequence a match may run past the end and continue at the start. A site longer than the sequence never matches.
- **R4.** The enzyme cuts after `OFFSET` letters of the site. The position of a cut is the number of letters before it, from 0 to the length. On a circular sequence, a cut at the length is a cut at 0.
- **R5.** On a linear sequence, cuts at 0 and at the length do nothing and are left out. An uncut sequence is one fragment.
- **R6.** On a circular sequence, no cuts or one cut leaves one fragment of full length.
- **R7.** Print a header line `id sites cuts fragments`, tab separated, then a line for each record in order. `sites` is the number of matches. `cuts` is the cut positions, smallest first, separated by commas, or `-` if none. `fragments` is the fragment lengths, largest first, separated by commas.

## Example

The folder `example/` has input files, the command (`command.txt`) and the right output (`expected.txt`).
