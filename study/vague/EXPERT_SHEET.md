# What should the program do?

For a bioinformatician. About 15 minutes. There are no trick questions, and you don't need to look at our answers first.

For each line write one letter, and a few words if you like:

- **R**: refuse the file, with a message
- **C**: carry on, and say what the answer should be if it isn't obvious
- **E**: either is fine

## Any sequence file

| | Situation | R, C or E | Note |
|---|---|---|---|
| 1 | A FASTQ file stops half way through its last read | | |
| 2 | A read has more bases than quality letters | | |
| 3 | A read with no bases at all | | |
| 4 | The FASTQ file is empty | | |
| 5 | The FASTA file is empty | | |
| 6 | Two FASTA records have the same name | | |
| 7 | A FASTA record has a name but no sequence | | |
| 8 | There is text before the first `>` | | |
| 9 | Lower-case sequence | | |
| 10 | Windows line endings | | |
| 11 | A digit or a space inside a sequence | | |
| 12 | A DNA file with a letter such as `R` or `Y` in it, where the task only needs A, C, G and T | | |

## Trimming reads

| | Situation | R, C or E | Note |
|---|---|---|---|
| 13 | N in a read: is it counted when you work out percent GC? | | |
| 14 | Every read is thrown away. What should the mean quality say? | | |
| 15 | A base exactly at the quality limit: keep or trim? | | |

## Open reading frames

| | Situation | R, C or E | Note |
|---|---|---|---|
| 16 | Several ATGs before one stop: report the longest only? | | |
| 17 | A frame that runs off the end with no stop codon: report it? | | |
| 18 | A codon with an N in it, inside a frame | | |
| 19 | Positions for the reverse strand: counted from which end? | | |

## Primers

| | Situation | R, C or E | Note |
|---|---|---|---|
| 20 | A primer with an N | | |
| 21 | A primer of 5 letters | | |

## Protein search

| | Situation | R, C or E | Note |
|---|---|---|---|
| 22 | A protein with U (selenocysteine), which BLOSUM62 does not have | | |
| 23 | Two proteins with the same score: does their order matter? | | |
| 24 | A protein that scores 0: list it? | | |

## Mutations in a gene

| | Situation | R, C or E | Note |
|---|---|---|---|
| 25 | The reference does not start with ATG | | |
| 26 | The reference has a stop codon in the middle | | |
| 27 | The patient's gene is a different length | | |
| 28 | Changes that come after a new stop codon: report them? | | |

## Protein properties

| | Situation | R, C or E | Note |
|---|---|---|---|
| 29 | `*` at the end of a protein | | |
| 30 | X in a protein | | |

## Barcodes

| | Situation | R, C or E | Note |
|---|---|---|---|
| 31 | A read is equally close to two barcodes | | |
| 32 | N in the barcode part of a read | | |

## Codon usage

| | Situation | R, C or E | Note |
|---|---|---|---|
| 33 | A gene whose length does not divide by three | | |
| 34 | The same, for a mitochondrial gene | | |

## Duplicates

| | Situation | R, C or E | Note |
|---|---|---|---|
| 35 | Two sequences that differ only where one has an N | | |

## Restriction enzymes

| | Situation | R, C or E | Note |
|---|---|---|---|
| 36 | The site is only on the opposite strand, for an enzyme such as BsaI (`GGTCTC`) | | |
| 37 | On a plasmid, the site runs across the point where the sequence was opened | | |
| 38 | A plasmid that is cut once: how many fragments? | | |

**Anything here that no real scientist would care about? Anything important that is missing?**
