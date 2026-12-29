# Assumptions

The request left these open. Here is what the program does for each.

- **Output destination.** The cleaned FASTA and the counts go to standard output, as in `example/expected.txt`. Nothing is written to a file.
- **Output format.** Each kept sequence gets a header `>ID size=N`. ID is the first record's id (the first word of its header), so `>a first` becomes `>a`. The example shows this.
- **Which copy is kept.** The first record seen for each sequence is kept, with its original letter case. Its position in the output is where it first appeared.
- **Duplicate test.** Two records are duplicates if the sequences match ignoring case, or if one is the reverse complement of the other. Reverse-complement matching is applied only to sequences made of nucleotide letters (IUPAC codes, including U). Anything else, such as protein, is compared forward only.
- **Count.** `size=N` is the total number of records in that group, both strands included. A record that appears once has `size=1`.
- **Line wrapping.** Each sequence is written on one line, as in the example. Multi-line input sequences are joined.
- **Empty sequences.** Records with an empty sequence are grouped together like any other sequence.
- **Ambiguity codes.** N and other IUPAC codes are kept as written. Two sequences differing only by such codes are not treated as duplicates.
- **Errors.** No arguments: usage message, exit code 2. Missing file or unreadable input: error message on stderr, exit code 1. An empty file gives empty output and exit code 0.
- **Libraries.** Only biop-ai (`Bio.SeqIO`, `Bio.Seq.reverse_complement`) and the standard library are used.
