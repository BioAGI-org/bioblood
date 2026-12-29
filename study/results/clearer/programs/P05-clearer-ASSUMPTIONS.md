# Assumptions and decisions

The request left these points open. Each is a choice I made without asking the scientist.

## Input
- Each file must hold exactly one FASTA record (one gene). Two or more records stop the program, because it cannot tell which gene to compare.
- Sequences are read as DNA. Letters are case-insensitive: lowercase is accepted and noted.
- `U` is accepted as RNA and treated as `T`, with a note. A sequence with both `U` and `T` is an error.
- Ambiguity codes (R, Y, S, W, K, M, B, D, H, V, N) are accepted. A codon containing one is reported with effect `unclear (ambiguous base)`, not classified as missense or synonymous.
- Whitespace and line breaks inside the sequence are ignored (standard FASTA).

## Damaged input (program stops, exit status 1, no table written)
- File missing, not readable as FASTA, no record, empty sequence.
- Characters that are not nucleotide letters: digits, `-` (alignment gaps), punctuation.
- Sequences of different lengths. The request says they are the same length. An insertion or deletion would shift every later codon, so the program refuses rather than guessing.
- Both `U` and `T` in the same sequence.

## Unusual but valid input (carries on, notes written to stderr)
- Lowercase letters, RNA `U`, ambiguity codes.
- Length not a multiple of 3. Differences in the trailing partial codon are listed with effect `not translated (incomplete codon)`.
- Internal stop codons in the reference or the sample. Noted with codon numbers.
- Identical sequences. The table has only the header line.

## Translation and output
- Standard genetic code (NCBI table 1, the default). Translation is done with biop-ai (`Bio.Seq`).
- Reading frame starts at base 1. The first codon is codon 1 (1-based numbering).
- Only codons that differ are listed. Codons identical in both sequences are omitted.
- One row per differing codon, even if more than one base in that codon changed.
- Output is tab-separated with the header `codon reference sample change effect`, matching `example/expected.txt`. Notes go to stderr, so stdout stays a clean table.
- Change notation is `<reference aa><codon number><sample aa>`, with `*` for stop, e.g. `R3H`, `W2*`.
- Effect labels:
  - `synonymous`: same amino acid.
  - `missense`: different amino acid, neither is a stop.
  - `nonsense`: sample codon is a stop, reference is not.
  - `stop-loss`: reference codon is a stop, sample is not. The protein may be extended. The extent is not checked.
  - `unclear (ambiguous base)`: see above.
  - `not translated (incomplete codon)`: trailing partial codon.
- The program does not check for a start codon (ATG), frameshifts, splice sites, or whether the gene is coding. It does not judge clinical significance. Effects are only protein-level consequences of the substitution.

## Exit status
- 0: table written (possibly with no rows).
- 1: damaged input.
- 2: wrong number of arguments.
