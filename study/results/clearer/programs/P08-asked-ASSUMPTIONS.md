# Assumptions and decisions

The request left these open. Each one is a choice I made, so change it if the scientist wants otherwise.

## Input
- **Format:** FASTA. Each record is a `>` header line followed by one or more sequence lines. Sequence lines are joined.
- **Sequence contents:** Bases A, C, G, T. IUPAC ambiguity codes (R Y S W K M B D H V N) are allowed.
- **Lowercase bases** are accepted and treated as upper case. This is reported as "odd".
- **Blank lines** are ignored. Windows (CRLF) line endings are accepted with the carriage returns removed, reported as "odd".
- **Sequence name** is the first word of the header. Repeated names are reported as "odd".

## What counts as "damaged" (stop, exit status 1, no table printed)
- Empty file, or no `>` header at all.
- Sequence lines before the first `>` header.
- A header with no name, or a record with no sequence.
- Characters other than the allowed set. This includes gaps (`-`), spaces inside a sequence, digits, `U` (RNA), and any non-ASCII or NUL bytes.
- A record shorter than one codon (under 3 bases).

## What counts as "odd" (warning on stderr, processing continues)
- Sequence length not a multiple of 3. The trailing 1–2 bases are ignored.
- A record that does not start with a start codon for the chosen code, or does not end with a stop codon.
- An internal stop codon. It is counted like any other codon.
- Lowercase bases, CRLF line endings, and repeated sequence names.
- Codons containing ambiguity codes are skipped. The total skipped is reported.

## Counting rules
- Codons are read in frame 0 from the start of each record, with no reading-frame guessing.
- Every codon is counted, including stop codons (`*`). Ambiguous codons are not counted at all, so they are absent from both the codon counts and the amino acid totals.
- Records are pooled: counts are summed over all genes in the file. There is no per-gene output.

## Output
- Stdout: a tab-separated table with a header line and all 64 codons in alphabetical order (`AAA` first, `TTT` last). This matches `example/expected.txt` exactly.
- `amino` is the one-letter amino acid, or `*` for stop.
- `fraction` is `count / total codons for that amino acid` (the same amino acid group, which includes stops as one group), printed to 4 decimal places. This is the synonymous-codon share. It is `NA` when the amino acid has no codons at all.
- Warnings and errors go to stderr, so stdout stays a clean table.

## Genetic code
- `TABLE` must be 1, 2 or 11. Anything else exits with status 2.
- Codon tables come from Biopython (biop-ai): `Bio.Data.CodonTable.unambiguous_dna_by_id`. Table 2 (vertebrate mitochondrial) makes AGA and AGG stops, TGA Trp, and ATA Met. Table 11 has the same codons as table 1, with different start codons.

## Exit status
- 0: success (warnings may still be printed).
- 1: damaged input.
- 2: bad arguments or unreadable file.
