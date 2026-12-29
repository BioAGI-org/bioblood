# Assumptions and decisions

The request left these points open. Where it was silent, I chose the option below.

1. **Output format.** The example shows the format, so I copied it exactly: a tab-separated table with header
   `codon	amino	count	fraction`, all 64 codons in alphabetical order (AAA first, TTT last). The example's
   `expected.txt` is reproduced byte for byte.
2. **Fraction.** I read "how the codons for each amino acid share the work" as
   `count / (total count of all codons for that amino acid)`, printed to 4 decimals. If the total is 0 the
   value is `NA`. This matches the example (ATG = 1.0000, GCC = 0.5000, GCA = 0.0000, unused codons = NA).
3. **Stop codons** are counted like any other codon and grouped under amino `*`. Their fractions are shared
   among the stops of the chosen genetic code. Internal stops are counted, not treated as errors.
4. **Genetic code.** `TABLE` must be 1, 2 or 11, and any other value is rejected with exit code 2. The codon
   assignments come from Biopython's `CodonTable` for that table. Table 2 reads AGA and AGG as stop, ATA as
   Met and TGA as Trp. Table 11 has the same codon assignments as table 1; only its alternative start codons
   differ, and those are not used here.
5. **Reading frame.** Each record is split into codons from its first base (frame 1). Reverse complements
   are not considered, and no ORF search is done.
6. **Case.** Sequences are upper-cased before counting, so `atg` counts as `ATG`.
7. **Ambiguous or non-ACGT triplets** (for example `GCN`, or triplets with `-` or `N`) are skipped, not
   guessed. The number skipped is reported on stderr.
8. **Partial trailing codon.** If a record's length is not a multiple of 3, the leftover 1–2 bases are
   ignored. The number of such records is reported on stderr.
9. **Several sequences.** All records in the FASTA file are pooled into one set of counts. Per-gene output
   is not produced.
10. **Summary line.** A one-line summary (records, codons counted, skipped, partial) goes to stderr, so
    stdout holds only the table.
11. **Errors.** A missing or unreadable file, or a file that cannot be parsed as FASTA, gives a message on
    stderr and exit code 1. An empty FASTA file is not an error: it produces an all-zero table, with every
    fraction `NA`.
12. **Input format.** Only FASTA is read (through Biopython's `SeqIO`). Sequences are not checked to be
    coding sequences, and a sequence that is not a multiple of 3 long is not flagged beyond the count above.
