# Assumptions

The request left these open. Each one is my decision.

- **Input.** A FASTA file, given as the one argument to `./run`. Several records are allowed.
- **Protein id.** The first word of each FASTA header (`>one first` gives `one`).
- **Output.** Tab-separated text to standard output, with a header line. Columns: `id`, `length`, `weight`, `gravy`, `aromaticity`, `extinction`. This matches `example/expected.txt`. Redirect with `>` to save a file.
- **Number formats.** Weight to 2 decimals, GRAVY and aromaticity to 4 decimals, extinction as a whole number. This matches the example.
- **Stop codons.** A trailing `*` is removed before scoring and is not counted in `length`. This matches the example (`MCCYW*` has length 5).
- **Whitespace and case.** Spaces, tabs and line breaks inside a sequence are removed. Letters are upper-cased.
- **Molecular weight.** Average isotope masses (Biopython default), in Daltons. The weight includes one water, as Biopython computes it.
- **GRAVY.** Kyte-Doolittle scale, averaged over all residues (sum divided by length).
- **Aromaticity.** Fraction of residues that are F, W or Y (Lobry 1994 definition).
- **Extinction coefficient at 280 nm.** Units M^-1 cm^-1. Each Trp counts 5500, each Tyr 1490. Cysteines are assumed paired into cystines, so each pair adds 125. An odd cysteine count leaves one cysteine unpaired and adds nothing for it. This is the "cystines" value from Biopython, which matches the example.
- **Non-standard letters.** Any letter other than the 20 standard amino acids (for example X, B, Z, U, O, or an internal `*`) means the record cannot be scored. I keep its row, print `NA` in the four value columns, and write a warning to stderr. The other records still run.
- **Empty records.** A header with no sequence gives length 0 and `NA` values, with a warning.
- **Duplicate ids.** Both rows are printed. Nothing is merged.
- **Errors.** A missing or unreadable file, or a file that is not FASTA, prints an error to stderr and exits with code 1. No argument prints a usage line and exits with code 2. A file with no records prints only the header and a warning.
- **Exit code when some records are NA.** Still 0, because the run completed. The warnings on stderr show which records failed.
