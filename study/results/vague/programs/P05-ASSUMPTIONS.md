# Assumptions

The request left these open. This is what the program does for each.

- **Reading frame.** The gene starts at the first base and is read in codons of 3 bases from there. Codon numbers start at 1.
- **Genetic code.** Standard (NCBI table 1), taken from biop-ai.
- **Input.** Each file must hold exactly one FASTA record. Letters are case-insensitive. `U` is read as `T`.
- **Equal length only.** If the two sequences differ in length, the program stops with an error and prints nothing else. Insertions and deletions are not analysed.
- **Partial last codon.** If the length is not a multiple of 3, the trailing 1 or 2 bases are ignored and a warning goes to stderr.
- **Output.** Tab-separated, with the header row from `example/expected.txt`. One row per codon that differs. Codons that are the same are not listed. If nothing differs, only the header is printed.
- **Change column.** Reference amino acid, codon number, sample amino acid, using one-letter codes. `*` is a stop.
- **Effect labels.**
  - `synonymous`: same amino acid. Stop to stop (for example TAA to TAG) also counts as synonymous.
  - `missense`: different amino acid, neither side a stop.
  - `nonsense`: a stop codon is created in the sample.
  - `stop lost`: the reference stop codon is changed to an amino acid.
- **Non-ACGT bases** (for example `N`). The codon is still listed. Its change shows `X` and the effect is `undetermined (non-ACGT base)`. It is not guessed.
- **Several changes in one codon.** Listed once, as one row, with the codon as it is in the sample.
- **Output destination.** Standard output. Errors go to stderr with exit code 1.
- **Not checked.** The program does not check whether the sequences are a real coding sequence, and it does not check for frameshifts, splice sites or protein domains.
