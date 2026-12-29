# Assumptions and decisions

The request left these open. This is what the program does and why.

## Input and output

- **Input format.** FASTA, read with Biopython's `SeqIO`. Each record is one gene (coding sequence). Sequences are in the forward (5'→3') direction, read from the first base in frame.
- **Output.** A tab-separated table to stdout, with the header `codon  amino  count  fraction`.
  - One row for each of the 64 DNA codons, sorted alphabetically (as in `example/expected.txt`).
  - `amino` is the one-letter amino acid under the chosen genetic code. Stop codons are `*`.
  - `count` is how often the codon occurs across all records, from the first codon of each record.
  - `fraction` is `count` divided by the total count for that codon's amino acid (its synonymous codons pooled), to 4 decimal places. It is `NA` when the amino acid never occurs, as in the example.
  - Stop codons form one group, `*`, so their fractions are shares of all stops used.
- **Notes and errors go to stderr,** so stdout is only the table and can be redirected to a file.

## Genetic codes

- `TABLE` must be exactly `1`, `2` or `11`. Anything else is a usage error (exit 2).
- Codon→amino acid mapping comes from Biopython's `CodonTable`.
  - Table 1 and table 11 give the same codon→amino-acid mapping. Table 11 differs only in which codons can start translation, which this counting does not use. So `11` gives the same table as `1`.
  - Table 2 (vertebrate mitochondrial) differs from table 1: `ATA` is Met, `TGA` is Trp, and `AGA`/`AGG` are stops. The table is shaped by the stop codons of the chosen code.

## Damaged input (stops with exit 1, no table printed)

The program stops on any of these:
- The file cannot be read, is empty, or has no `>` header line.
- A record has a header but no sequence (truncated file).
- A sequence has characters other than the DNA bases `A C G T`, IUPAC ambiguity letters (`R Y S W K M B D H V N`), or case variants of these. Digits, `*`, `-`, and `U` (RNA) count as damage. I chose this because `U` or gaps in gene sequences usually mean the file came from another tool or was mangled.
- A sequence length is not a multiple of 3. I read this as a truncated gene, not a usable one.

## Odd but usable input (reported on stderr, processing continues)

- **Lower-case bases** are converted to upper case.
- **Ambiguous codons** (any codon with an IUPAC letter, such as `GCN`) are skipped, not resolved to an amino acid. The example requires this: `GCN` is not counted.
- **Internal stop codons** (a stop codon before the last codon of a record) are reported. They are still counted.
- **No terminal stop codon** (the last codon is not a stop) is reported. The example's `g2` ends in `TGA`, which is a stop under table 1 but not under table 2, so table 2 reports it.
- **Duplicate record IDs** are reported.
- **Empty record IDs** are reported.
- Notes are capped at 10 lines per kind, then a summary line.
- Start codons are not checked. Valid starts differ by table and are not needed for codon counts.

## Other choices

- Records are counted as one pool. Per-gene counts are not reported.
- The codon count starts at the first base of each record. Frame is not guessed.
- Ambiguous codons are excluded from the per-codon counts and from the total used for fractions.
- Warnings never change the exit code. Only damage (exit 1) and bad arguments (exit 2) do.
