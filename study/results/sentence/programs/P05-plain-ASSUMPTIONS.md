# Assumptions and decisions

The request left the following open. Here is what the program does for each.

## Input
- Both files are FASTA. The sequence is the coding sequence (CDS) of the gene, starting at base 1 in the reading frame (codon 1 = bases 1–3). No introns, no UTRs, no reverse-strand handling.
- Only the first record is used if a file has several. A warning goes to stderr.
- Case does not matter; sequences are upper-cased.
- If the two sequences have different lengths, the program stops with an error (exit 2). The request says the changes are single-letter substitutions, so a length difference suggests an insertion, deletion or wrong file, and guessing would be wrong.
- If a sequence length is not a multiple of 3, the trailing 1–2 bases are ignored with a warning.
- Only the standard genetic code (translation table 1) is used.

## Output
- Tab-separated, on stdout, with the header `codon reference sample change effect`, matching `example/expected.txt`.
- Only codons that differ are listed. A file with no differences prints just the header.
- Codon numbers are 1-based.
- `change` = reference amino acid + codon number + sample amino acid (e.g. `R3H`). A stop is written `*`, so a nonsense change is `W2*` and a stop removed is `*3Q`.

## Effect labels
- `synonymous`: same amino acid (includes stop→stop).
- `missense`: amino acid changes, neither side is a stop.
- `nonsense`: sample codon becomes a stop codon.
- `stop-lost`: reference stop codon is replaced by a sense codon.
- `unknown`: either codon contains a base other than A, C, G, T (e.g. N). The amino acid shown is only what Biopython's translation gives, so it is not reliable.
- Not classified: the program does not predict protein-level consequences beyond these labels (no SIFT/PolyPhen-type scores, no frameshift or splice analysis) and does not check for known clinical variants.

## Not done
- No check that the reference is a real ORF (e.g. starts with ATG, has a single stop at the end).
- No nucleotide-level (base-by-base) listing; only codon-level changes are reported, as requested.
- Errors go to stderr with exit status 2; a missing file or length mismatch are the only error cases handled.
