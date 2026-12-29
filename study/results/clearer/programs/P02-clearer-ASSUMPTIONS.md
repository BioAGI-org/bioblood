# Assumptions and decisions

The request left these open. Each one is a decision I made, not something the scientist confirmed.

## Output
- Output is tab-separated on stdout, with the header line from `example/expected.txt`. Notes and errors go to stderr, so stdout stays a clean table.
- `id` is the first word of the FASTA header (`seq1` from `>seq1 demo`).
- `start` and `end` are 1-based, inclusive, and always `start <= end`, as in the example. They are on the forward strand whichever strand the ORF is on. `strand` says which strand it is on (`+` or `-`).
- The stop codon is included in `start`..`end`, but not in `protein` or `length`.
- `length` is the number of amino acids, including the initial Met, excluding the stop. `MIN_LENGTH` is compared with this value. `MIN_LENGTH` must be 0 or more.
- Rows are ordered by record order in the file, then by start, end, and strand.

## What counts as an ORF
- Start codon: only ATG. GTG and TTG are not counted.
- Standard genetic code (NCBI table 1). Stops are TAA, TAG, and TGA.
- Both strands and all three frames of each strand are searched (6 frames).
- For each stop codon, only the first in-frame ATG after the previous stop is reported. So nested ATGs in the same frame are not reported separately: this is the longest ORF for each stop, and the usual "ORF finder" convention.
- An ATG with no stop before the end of the sequence is **not reported**. Its count is given on stderr. The example output has no such ORFs, so it cannot settle this; it is my choice.
- Ambiguous codons (for example `NNN`, or `TAR`, which is a stop only if both possibilities are stops) follow Biopython's translation. A codon that is not resolvable becomes `X` in the protein. An ORF with `X` in it is still reported, and a note is given on stderr.
- Sequences shorter than 3 bases give no ORFs.

## Input and what counts as damage
The program reads and checks the whole file before writing anything. If the file is damaged, it prints nothing on stdout, prints an error on stderr, and exits with status 1. Damage is:
- the file cannot be read (missing, permissions);
- the file is empty, or contains no `>` header;
- sequence data before the first header;
- a header with no identifier (`>` alone);
- any byte that is not ASCII text (for example NUL or binary);
- any character in a sequence line that is not an IUPAC DNA letter (`ACGTNRYSWKMBDHV`), once upper-cased. So digits, `*`, `-`, and protein letters such as `E`, `F`, `L`, `Q` are damage, and so is `X`.

Damage that cannot be detected: a file truncated cleanly at a line boundary looks like a valid shorter file. Nothing in the format can show that.

## Unusual but valid (carried on; a note is printed to stderr)
- Lower-case sequence (soft-masked genomes): read as upper case.
- `U` in a sequence: read as `T`, in case the file is RNA.
- Spaces or tabs inside sequence lines: removed.
- Windows (`\r\n`) line endings and blank lines: accepted silently.
- Ambiguous bases (`N` and other IUPAC codes): kept; ORFs that cover them may contain `X`.
- A header with no sequence: skipped, with a note. It is not treated as damage, because it might be a placeholder.
- ATGs running off a sequence end: counted and noted (see above).

## Not handled
- Compressed input (`.gz`), and reading from standard input.
- Multiline or other header formats beyond a single `>` line.
- Duplicate sequence identifiers: both are reported as given.
- Circular genomes: ORFs do not wrap around the sequence end.
