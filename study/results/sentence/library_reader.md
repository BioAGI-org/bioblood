Biopython 1.89, `Bio.SeqIO.parse`

| Format | Damage | What the reader returns |
|---|---|---|
| fasta | empty file | accepts: `[]` |
| fasta | only blank lines | rejects: This FASTA file contains comments at the beginning of the file, which are not allowed by the 'fasta' parser |
| fasta | text before the first record | rejects: This FASTA file contains comments at the beginning of the file, which are not allowed by the 'fasta' parser |
| fasta | record with no sequence | accepts: `[('a', ''), ('b', 'ACGT')]` |
| fasta | last record with no sequence | accepts: `[('a', 'ACGT'), ('b', '')]` |
| fasta | same name twice | accepts: `[('a', 'ACGT'), ('a', 'GGGG')]` |
| fasta | digit in sequence | accepts: `[('a', 'AC1GT')]` |
| fasta | space inside sequence | accepts: `[('a', 'ACGT')]` |
| fasta | the letter ß in a protein | rejects: 'ascii' codec can't decode byte 0xc3 in position 1: ordinal not in range(128) |
| fasta | length not in threes | accepts: `[('a', 'ACGT')]` |
| fastq | empty reads file | accepts: `[]` |
| fastq | empty read | accepts: `[('a', 'ACGT'), ('b', '')]` |
| fastq | bad read in the middle | rejects: Lengths of sequence and quality values differs for b (4 and 21) |
| fastq | qualities cut short | rejects: Lengths of sequence and quality values differs for a (4 and 2) |
| fastq | too many qualities | rejects: Lengths of sequence and quality values differs for a (4 and 6) |
| fastq | last read cut after sequence | rejects: End of file without quality information |
| fastq | last read cut after plus | rejects: Unexpected end of file |
| fastq | no plus line | rejects: End of file without quality information |
