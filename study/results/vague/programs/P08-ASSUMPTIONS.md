# Assumptions

The request left these open. Where it was silent, this is what the program does.

1. **Input.** `genes.fasta` is a FASTA file of DNA genes. Each record is read in frame from its first base. Sequences can be lower case or wrapped over lines.
2. **Codons with non-ACGT bases are skipped.** Any codon containing N, a gap or another letter is not counted. The number skipped is printed to stderr.
3. **Trailing partial codon is ignored.** If a sequence length is not a multiple of 3, the leftover bases at the end are not counted.
4. **Stop codons are counted.** They are shown with amino acid `*` and form their own synonymous family (TAA, TAG, TGA under table 1).
5. **Genetic code.** TABLE accepts only 1, 2 or 11, as the request says. The code tables come from Biopython's `Bio.Data.CodonTable`. Table 2 changes TGA to W, ATA to M, and AGA/AGG to stop. Table 11 gives the same codon-to-amino-acid mapping as table 1; it differs only in start codons, which this program does not use.
6. **Fraction meaning.** `fraction` = count of this codon / total count of all codons for the same amino acid (its synonymous family, under the chosen table). Each family sums to 1.
7. **NA.** If the amino acid never appears in the input, its codons show `NA` for fraction (no division by zero).
8. **Number format.** Fractions have 4 decimal places.
9. **Output.** A tab-separated table to stdout, with header `codon amino count fraction`, one row for each of the 64 codons, sorted alphabetically. The summary line goes to stderr, so stdout can be redirected cleanly.
10. **Errors.** A TABLE other than 1, 2 or 11 gives a usage message and exit code 2. A missing or unreadable file, or a file that is not FASTA, gives an error message and exit code 1.
11. **RNA input.** A `U` base is not converted to `T`. A codon with U is skipped like any other non-ACGT codon.
12. **Reading frame.** Only the forward strand, frame 1, is counted. Reverse complement is not used.
