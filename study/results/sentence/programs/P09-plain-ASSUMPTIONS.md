# Assumptions and decisions

The request left these open. Each one is a decision I made without asking.

1. **Duplicate means same sequence on either strand.** A record is a duplicate if its sequence equals an earlier record's sequence, or the reverse complement of it. This is the reading the example supports (`ACCGT` is the reverse complement of `ACGGT`).
2. **Case is ignored when comparing.** `acgt` and `ACGT` are duplicates. The kept sequence is output exactly as it first appeared, including its case.
3. **Protein or non-DNA input is not reverse-complemented.** If a sequence contains any character outside the IUPAC DNA set (`ACGTNRYSWKMBDHV-`), only identical forward sequences count as duplicates. A protein sequence made only of those letters would be wrongly treated as DNA; I judged that rare.
4. **Which record is kept.** The first occurrence in the file. Its ID is kept, and its description (the text after the first space in the header) is dropped, as in the example.
5. **Header format.** `>ID size=N`, where N is the total number of copies across both strands, including the kept one. This is how the "how many copies of each" is reported. Nothing else is printed to stdout.
6. **Output order.** Groups appear in order of first occurrence in the input.
7. **Line wrapping.** Each sequence is written on a single line, as in the example. Input that is wrapped across lines is joined. If you want wrapping at 60 or 80 columns, that is a small change.
8. **Input.** One FASTA file path as the argument, or `-` for stdin. A missing or unreadable file gives an error on stderr and exit code 1. An empty file gives empty output and exit code 0.
9. **Ambiguous bases are not collapsed.** `N` and other IUPAC codes are compared literally. For example, `ACGN` is not treated as a duplicate of `ACGA`.
10. **Gaps.** `-` is treated as a nucleotide character for the DNA check and is reverse-complemented as a gap. Sequences with gaps are compared as written.
11. **Memory.** The whole file is read into memory. This is fine for typical FASTA sizes, but would be a problem for a very large file.
