# What the expert said, against what our task sheets say

29 December 2026. Dan Bolser, a bioinformatician and an author of this study, answered the 34 questions of [EXPERT_SHEET.md](EXPERT_SHEET.md) on cards, in free text. The comparison below was made afterwards by the AI agent
that wrote the task sheets, so the wording of each answer is a summary.

Dan had seen earlier reports of the study. They mentioned two of the answers: that a cut-off FASTQ file should be refused (1), and that enzymes cut both strands (34).

**The expert agreed with our sheets on 20 of 34, disagreed on 10, and gave no clear verdict on 4.**

| | Situation | The expert | Our sheets | |
|---|---|---|---|---|
| 1 | FASTQ file cut short | fail | refuse | agree |
| 2 | More bases than qualities | fail | refuse | agree |
| 3 | A read with no bases | fail | refuse | agree |
| 4 | Empty FASTQ file | fail | refuse | agree |
| 5 | Empty FASTA file | an error, though no results is also logical | refuse | agree |
| 6 | Two records with one name | error, return nothing | refuse | agree |
| 7 | A name with no sequence | error | refuse | agree |
| 8 | Text before the first record | fail, except perhaps lines starting with `#` | refuse | agree |
| 9 | Lower case | ignore the case | same as upper case | agree |
| 10 | Windows line endings | handle quietly | accept | agree |
| 11 | Digits or spaces in a sequence | fail | refuse | agree |
| 12 | `R` in a DNA sequence | fine in principle; depends on the analysis | refuse | no verdict |
| 13 | N in percent GC | leave out (a guess) | leave out | agree |
| 14 | Nothing kept | NA | NA | agree |
| 15 | Quality equal to the limit | whatever is standard | keep | agree, as keeping is usual |
| 16 | Two starts, one stop | report both, as two transcripts | report the longer only | **disagree** |
| 17 | No stop before the end | report, marked as incomplete | leave out | **disagree** |
| 18 | N in a frame | X in the protein | X | agree |
| 19 | N in a primer | calculate, with a range over the four bases | refuse | **disagree** |
| 20 | Primer of 5 letters | calculate, with a note | refuse | **disagree** |
| 21 | Selenocysteine | anything, if it is made clear to the user | score as X, saying nothing | no verdict |
| 22 | Equal scores | report both | report both, in file order | agree |
| 23 | Scores of 0 | report them if asked for | leave out | **disagree** |
| 24 | Reference without ATG | hard to call; ignoring it seems fine | refuse | no verdict |
| 25 | Early stop in the reference | not clear from the answer | refuse | no verdict |
| 26 | Different lengths | report an insertion or deletion | refuse | **disagree** |
| 27 | Changes after a new stop | report the shortened protein, not each later change | report each change | **disagree** |
| 28 | X in a protein | use average values, and report the X | refuse | **disagree** |
| 29 | Read as close to two barcodes | drop as failed | count as ambiguous, given to no sample | agree |
| 30 | N in a barcode | matches any base, so not a mismatch | a mismatch | **disagree** |
| 31 | Length not in threes | error | refuse | agree |
| 32 | N in a codon | ignore the codon | skip | agree |
| 33 | Same but for an N | keep both | not duplicates | agree |
| 34 | Site on the opposite strand | cut there too | not cut | **disagree** |

## The pattern

The expert drew a line that our sheets did not:

- **A broken file: stop, and say so.** Agreement here was complete: questions 1 to 8 and 11.
- **Odd but real biology: do your best, and tell the user.** Unknown letters, rare amino acids, short primers, incomplete genes, insertions. Our sheets refused most of these, or handled them without a word.

In the expert's words on selenocysteine, any choice is defensible "so long as it's clear to the user". So an error is silent not only when a number is wrong, but when the program makes a choice and does not say so.

## Cautions

One expert, who is an author. Some questions were unclear, and we asked three again. Another expert might well differ, for example on 16, where many programs report only the longest frame.
