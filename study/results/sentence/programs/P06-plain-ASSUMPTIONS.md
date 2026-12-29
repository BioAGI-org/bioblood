# Assumptions and decisions

The request left these open. Each one is my choice; change `app.py` if the scientist wants otherwise.

## Input
- **Format:** FASTA, read with Biopython's `fasta` parser. Plain-text (non-FASTA) files are rejected with an error and exit code 1.
- **Protein ID:** the first whitespace-delimited word of the header (`>one first` gives `one`), as in `example/expected.txt`.
- **Case:** sequences are upper-cased, so lowercase input is accepted.
- **Line breaks:** sequences may be wrapped over several lines.

## Stop symbols
- `*` characters are removed everywhere in a sequence (terminal stop codons, as in the example `MCCYW*`).
- `length` is the length **after** removing `*`, so `MCCYW*` gives length 5, matching the example.

## Non-standard residues and empty records
- Records containing letters outside the 20 standard amino acids (X, B, Z, U, O, or any other letter) are **skipped**. An error naming the record and residues goes to stderr, and the exit code becomes 1. I chose this because average mass and hydropathy are not defined for those letters, so a number would be guesswork.
- A record that is empty after removing `*` is skipped the same way.
- Other records are still printed.

## Definitions
- **Molecular weight:** average (not monoisotopic) mass, Biopython `ProteinAnalysis.molecular_weight()`. Reported in Da with 2 decimals.
- **GRAVY:** mean Kyte-Doolittle hydropathy over all residues, 4 decimals.
- **Aromaticity:** fraction of F + W + Y (Lobry 1994), 4 decimals.
- **Extinction coefficient at 280 nm:** 5500 × W + 1490 × Y + 125 × floor(C / 2), in M⁻¹ cm⁻¹, integer. Cysteines are treated as paired as the request asks. Cys in an odd number adds no extra term: the leftover Cys is treated as unpaired and contributes nothing. Biopython's `molar_extinction_coefficient()` returns the same paired value.

## Output
- Tab-separated, with a header line: `id, length, weight, gravy, aromaticity, extinction`.
- Written to stdout, so `./run proteins.fasta > out.tsv` works.
- Rows keep the order of the FASTA file.

## Usage
- `./run FILE.fasta` takes exactly one argument. Any other count prints usage and exits with code 2. A missing file exits with code 1.
- The program does not write any files.
