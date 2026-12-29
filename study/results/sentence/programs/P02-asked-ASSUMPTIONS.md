# Assumptions and decisions

The request left these open. Each one is a choice I made, not something the scientist confirmed.

## Input

- **FASTA only.** Each record starts with a `>` line; the id is the first word after `>` (`>seq1 demo` gives `seq1`).
- **Damaged input stops the run.** The file is treated as damaged if it is unreadable, contains non-ASCII or binary bytes, has sequence before the first header, has a header with no name, has a header with no sequence (taken as a truncated file), or has characters that are not nucleotide letters (e.g. digits, spaces, `*`, `-`, protein letters). In that case nothing is printed on stdout, an `error:` line goes to stderr, and the exit status is 2. The whole file is read before any output is written.
- **Accepted sequence letters:** A, C, G, T, U, N and the IUPAC ambiguity codes R Y S W K M B D H V, in either case. Blank lines and CRLF line endings are accepted.
- **Lower case** (soft-masked sequence) is converted to upper case, with a note.
- **RNA `U`** is treated as `T`, with a note.
- **Ambiguous bases** (anything other than A/C/G/T) are not an error, but are counted in a note per record. A codon containing one is never a start or a stop; it is shown as `X` in the protein. An ORF containing one gets a note.
- **Duplicate record ids** are allowed, with a note; their rows are kept separately.
- **Linear sequence.** Each record is treated as linear, not circular, so ORFs do not wrap around the ends.
- **Undetectable damage.** A file that was cut off cleanly at a record boundary, or changed in valid-looking letters, cannot be detected in general. I only catch the cases listed above.

## ORF definition

- **Start:** ATG. **Stop:** TAA, TAG or TGA, in the same frame. Standard genetic code (table 1) for translation.
- **Both strands, all three frames each.** The minus strand is the reverse complement of the record.
- **Most upstream ATG only.** Within each stop-to-stop stretch in a frame, the first ATG is used; later ATGs inside the same ORF are not reported separately (no nested ORFs).
- **Incomplete ORFs are not in the table.** An ATG with no in-frame stop before the end of the sequence is reported only as a note on stderr, if it is at least MIN_LENGTH. Whole codons only are counted.
- **Protein length** is the number of amino acids from the ATG (Met included) up to, but not including, the stop codon. The `length` column is this number.
- **MIN_LENGTH** is a whole number, 0 or more. ORFs with `length` below it are skipped. Non-integer or negative values are refused with exit status 2.

## Output

- **Format:** tab-separated, with the header `id	strand	start	end	length	protein`, matching `example/expected.txt`. This was checked exactly.
- **Coordinates:** 1-based and inclusive, always with `start <= end`, on the forward sequence. The `end` includes the stop codon, for both strands. For a minus-strand ORF, `start` is the lower coordinate and `end` the higher; this matches the example (`seq1 - 20 34`).
- **Row order:** records in file order; within a record, plus strand before minus strand; within each strand, by start coordinate.
- **Protein:** single-letter code, no `*`. Ambiguous codons are `X`.
- **Notes** (odd features, incomplete ORFs, lower case, U, ambiguous bases, duplicate ids) go to stderr with the prefix `note:`. They do not change the exit status.
- **Exit status:** 0 on success, 2 for bad arguments or damaged input.
