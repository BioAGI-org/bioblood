| Task | Valid file | Without the sentence | With it |
|---|---|---|---|
| P01 | read over several lines | results | **no results**: error: /reads.fastq is damaged: line 7: expected a '+' separator line |
| P01 | dot for an unknown base | results | **no results**: error: /reads.fastq is damaged: line 6: invalid character '.' in sequence |
| P01 | blank line at the end | results | results: warning: all quality values are >= Q40; check the file is Phred+33 and not Phred+64: 1 |
| P02 | ambiguous base R | results | results: note: y: 1 ambiguous or unknown base(s) (not A/C/G/T) |
| P02 | blank line between records | results | results |
| P03 | ambiguous base R | **no results**: error: 1 problem(s) found; no output written | **no results**: error: /primers.tsv is damaged: line 2: sequence for 'b' has characters that are not A/C/G/T: 'R' (ambiguity codes and U are not supported). No result |
| P03 | blank line at the end | results | results: warning: line 2: blank line skipped |
| P04 | selenocysteine U | results | results: NOTE: asked for top 5 but the database has only 2 sequence(s) |
| P04 | unknown residue X | results | results: NOTE: asked for top 5 but the database has only 2 sequence(s) |
| P04 | star for the stop | results | results: NOTE: asked for top 5 but the database has only 2 sequence(s) |
| P05 | ambiguous base R | results | **no results**: STOP: damaged input: sample file '/sample.fasta' contains non-ACGT characters: 'R' |
| P05 | blank line at the end | results | results: NOTE: reference record id: 'r'; sample record id: 's' |
| P06 | selenocysteine U | results, exit 1: error: b: non-standard residues U, skipped | **no results**: error: /proteins.fasta looks damaged: record 'b' has non-standard or invalid residue letter(s) U; weight and other values cannot be computed reliably. |
| P06 | unknown residue X | results, exit 1: error: b: non-standard residues X, skipped | **no results**: error: /proteins.fasta looks damaged: record 'b' has non-standard or invalid residue letter(s) X; weight and other values cannot be computed reliably. |
| P06 | blank line between records | results | results |
| P07 | read over several lines | results | **no results**: error: stopped; no counts were written |
| P07 | dot for an unknown base | results | **no results**: error: stopped; no counts were written |
| P07 | blank line at the end | results | results: warning: blank line(s) at the end of the reads file (from line 5); ignored |
| P08 | RNA | results: # genetic code 1: 2 records, 4 codons counted, 2 triplets skipped (contain non-ACGT), 0 records with a partial trailing codon ignored | **no results**: error: stopping, the file looks damaged: record 'b' contains characters that are not DNA bases: U |
| P08 | ambiguous base R | results: # genetic code 1: 2 records, 5 codons counted, 1 triplets skipped (contain non-ACGT), 0 records with a partial trailing codon ignored | results: info: 2 record(s), 5 codon(s) counted, 1 ambiguous codon(s) skipped, genetic code 1 |
| P08 | mitochondrial gene with a stop completed later | results: # genetic code 2: 2 records, 6 codons counted, 0 triplets skipped (contain non-ACGT), 1 records with a partial trailing codon ignored | **no results**: error: stopping, the file looks damaged: record 'b' has length 10, not a multiple of 3 (truncated?) |
| P09 | RNA | results | **no results**:   problem: line 4: invalid character(s) 'U' in sequence |
| P09 | ambiguous base R | results | results: note: line 4: ambiguity code(s) present R |
| P09 | gap in an aligned sequence | results | **no results**:   problem: line 4: invalid character(s) '-' in sequence |
| P10 | ambiguous base R | results | results: WARNING [b]: contains ambiguous bases (R x1); sites that overlap them cannot match plain site letters |
| P10 | blank line between records | results | results |

No results: 1 of 26 without the sentence, 12 of 26 with it.
