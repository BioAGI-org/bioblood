# Assumptions and decisions

The request left the following open. Each decision below was made without asking.

## Input
- The input is a FASTA file, possibly with several records. Each record is scanned on its own.
- `id` in the output is the first word of the FASTA header (for example `seq1` from `>seq1 demo`).
- Lower-case bases are accepted and treated as upper-case.
- Any character other than A, C, G or T (for example N or an IUPAC code) is treated as N.
  A codon containing N is never a start or stop codon, and it translates to X in the protein.

## Which ORFs are reported
- Start codon: ATG only. No alternative starts such as GTG or TTG.
- Stop codons: TAA, TAG and TGA.
- Reading frames: all three frames on each strand, so six frames in total.
- Within one frame, an ORF runs from the first ATG after the previous stop to the next stop.
  Later in-frame ATGs inside that ORF are not reported separately, so each stop gives at most one ORF.
  This is the longest ORF ending at that stop.
- An ATG with no stop codon before the end of the sequence is not reported.
  Such an ORF has no defined end, so it is treated as incomplete.
- Overlapping ORFs in different frames or on different strands are all reported.

## Coordinates and output
- `start` and `end` are 1-based and inclusive on the forward sequence, with `start <= end`
  on both strands. The `strand` column gives the reading direction. The example output uses this convention.
- The span includes the stop codon.
- `length` is the number of amino acids, not counting the stop codon. The example shows 4 for MAEK.
- `protein` is the translation without the stop codon.
- Output is tab-separated with a header line. Rows are ordered by record in file order.
  Within a record, plus-strand rows come first, then minus-strand rows. Each group is sorted by start.
- A header line is printed even when there are no ORFs.

## MIN_LENGTH
- MIN_LENGTH is compared to `length`, the protein length in amino acids. It is not a nucleotide length.
- ORFs with `length >= MIN_LENGTH` are kept. A value of 0 keeps all ORFs.
- MIN_LENGTH must be a non-negative whole number. Otherwise the program prints a usage error and exits with status 1.

## Errors
- A missing or unreadable file prints an error to stderr and exits with status 1.
  The header line may already have been printed by then.
- A wrong number of arguments prints the usage line and exits with status 1.
