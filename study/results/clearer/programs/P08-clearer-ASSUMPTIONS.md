# Assumptions and decisions

The request left the following open. Each point lists what the program does.

## Input
- The input is FASTA: each record starts with a `>` header line, and sequence follows on one or more lines.
- Only one reading frame is counted: codons start at base 1 of each record, and counting is non-overlapping.
- Codon counts come from every record in the file, with no per-gene breakdown.

## Genetic code (TABLE)
- TABLE must be exactly `1`, `2` or `11`. Anything else is a usage error (exit status 2).
- Codon assignments come from Biopython's NCBI tables (biop-ai).
- Table 1 and table 11 assign the same amino acid to every codon. They differ only in which codons may start a gene, and start codons are not used here, so the two give identical output.
- Table 2 (vertebrate mitochondrial) changes TGA to W (Trp), ATA to M (Met), and makes AGA and AGG stop codons.
- Stop codons are shown as `*` and grouped as one amino acid, as in the example.

## Counting
- Codons containing anything other than A, C, G or T are not counted. This covers N, other IUPAC ambiguity codes, `-` and `*`. The example confirms this: the `GCN` codon is not counted.
- Stop codons are counted, including ones in the middle of a record. Internal stops are reported in a note.
- Trailing bases that do not make a full codon are ignored, and a note says so.
- Lower case is upper-cased. RNA `U` is read as `T`. Both are reported in a note.

## Fraction
- `fraction` = this codon's count divided by the total count of all codons for the same amino acid under the chosen table. The fractions for one amino acid therefore sum to 1.
- Amino acids with zero total codons show `NA`, as in the example.
- Fractions are printed to 4 decimal places.

## Output
- The table goes to stdout: header line, then all 64 codons in alphabetical order. This matches the example, and the output for `example/genes.fasta` is byte-identical to `example/expected.txt`.
- Notes about unusual but valid input go to stderr, so stdout stays a clean table.

## Damaged file (stop)
The program stops with exit status 1, prints an error on stderr, and writes nothing to stdout. It stops for:
- An empty file, or a file with no `>` record at all.
- Sequence text before the first `>` header.
- A NUL byte, or bytes that are not valid UTF-8.
- A character in sequence data that is not an IUPAC nucleotide code, `-` or `*` (for example a digit or `E`).
- Spaces or tabs inside a sequence line.
- A file that cannot be opened or read. This is also exit status 1.

## Unusual but valid (carry on, report in a note)
- Lower-case bases, or mixed case.
- RNA `U` in place of `T`.
- Windows CRLF line endings.
- Blank lines, which are ignored.
- `;` comment lines, which are skipped.
- A header with no name, or a record with no sequence (it counts 0 codons).
- The same record name appearing more than once. Both records are counted.
- Sequence length not a multiple of 3.
- Ambiguity codes or gap symbols, which are skipped.
- Internal stop codons.
- A file with no complete ACGT codons at all. The table is printed with all zero counts and `NA` fractions.

## Not done
- Reverse-complement or other reading frames are not counted.
- No check is made that genes start with ATG or end with a stop codon.
- Protein FASTA is not supported. Protein letters are rejected as damage.
