# Assumptions

The request left these open. Decisions made:

1. **Start codon:** only ATG. No GTG or other alternative starts.
2. **Stop codons:** TAA, TAG, TGA (standard genetic code, table 1).
3. **Which ATG:** in each reading frame, the most upstream ATG after the previous stop is used. Later ATGs in the same frame are not reported separately (so each stop gives at most one ORF).
4. **No stop codon:** an ATG that runs off the end of the sequence without a stop is not reported.
5. **MIN_LENGTH unit:** amino acids, not nucleotides. The protein's length is compared to MIN_LENGTH and kept if it is greater than or equal to it. The stop codon is not counted. MIN_LENGTH must be 1 or more.
6. **Coordinates:** 1-based, inclusive, on the forward strand of the genome, so start is always less than or equal to end. `start` and `end` include the stop codon. For the minus strand, start is the leftmost base of the ORF on the forward strand (not the position where translation begins).
7. **Length column:** number of amino acids (same as the protein's length).
8. **Protein:** standard one-letter code, no stop symbol. Codons containing N or other ambiguous bases translate to X (via Biopython), and such codons are never counted as stops.
9. **Case:** lower- and upper-case bases are treated the same.
10. **Sequence IDs:** the first word of each FASTA header.
11. **Output order:** for each record, all plus-strand ORFs sorted by start, then all minus-strand ORFs sorted by start. A header line is always printed, even with no ORFs.
12. **Overlaps:** ORFs in different frames or on different strands may overlap. All are reported.
13. **Errors:** a missing or unreadable file, or a bad MIN_LENGTH, gives a message on stderr and a non-zero exit code.
