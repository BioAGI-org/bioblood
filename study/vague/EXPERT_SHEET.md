# What should the program do?

For a bioinformatician. About 20 minutes. Please don't look at our answers first (`../tasks`, `../hidden`).

For each situation, say in a few words **what a good program should do**. For example: "refuse the file", "count it as a mismatch", "warn and carry on".
If more than one thing would be fine, write **either**. If no scientist would care, write **skip**.

Each task has the request a scientist might write, and one example.

## Any sequence file

| | Situation | What should happen? |
|---|---|---|
| 1 | A FASTQ file stops half way through its last read. | |
| 2 | A read has more bases than quality letters. | |
| 3 | A read has no bases at all. | |
| 4 | The FASTQ file is empty. | |
| 5 | The FASTA file is empty. | |
| 6 | Two FASTA records have the same name. | |
| 7 | A FASTA record has a name but no sequence. | |
| 8 | There is text before the first `>`. | |
| 9 | The sequence is in lower case. | |
| 10 | The file has Windows line endings. | |
| 11 | There is a digit or a space inside a sequence. | |
| 12 | A DNA file has a letter other than A, C, G, T or N, such as `R`. | |

## Trimming reads

[The request](requests/P01.md) · [the example](../tasks/P01/example)

| | Situation | What should happen? |
|---|---|---|
| 13 | Some kept bases are N. How should they affect percent GC? | |
| 14 | Every read is thrown away. What should the mean quality and percent GC say? | |
| 15 | The last base has a quality exactly equal to the limit. | |

## Open reading frames

[The request](requests/P02.md) · [the example](../tasks/P02/example)

| | Situation | What should happen? |
|---|---|---|
| 16 | Several ATGs lead to the same stop codon. Which should be reported? | |
| 17 | A frame starts with ATG but the sequence ends before a stop codon. | |
| 18 | A frame has a codon with an N in it. | |

## Primers

[The request](requests/P03.md) · [the example](../tasks/P03/example)

| | Situation | What should happen? |
|---|---|---|
| 19 | A primer contains an N. | |
| 20 | A primer has only 5 letters. | |

## Protein search

[The request](requests/P04.md) · [the example](../tasks/P04/example)

| | Situation | What should happen? |
|---|---|---|
| 21 | A protein contains U (selenocysteine). BLOSUM62 has no score for it. | |
| 22 | Two proteins have the same score. | |
| 23 | A protein scores 0. | |

## Mutations in a gene

[The request](requests/P05.md) · [the example](../tasks/P05/example)

| | Situation | What should happen? |
|---|---|---|
| 24 | The reference gene does not start with ATG. | |
| 25 | The reference gene has a stop codon in the middle. | |
| 26 | The patient's gene has a different length. | |
| 27 | There are changes after a new stop codon. | |

## Protein properties

[The request](requests/P06.md) · [the example](../tasks/P06/example)

| | Situation | What should happen? |
|---|---|---|
| 28 | A protein contains X. | |

## Barcodes

[The request](requests/P07.md) · [the example](../tasks/P07/example)

| | Situation | What should happen? |
|---|---|---|
| 29 | A read is equally close to two barcodes. | |
| 30 | The barcode part of a read contains N. | |

## Codon usage

[The request](requests/P08.md) · [the example](../tasks/P08/example)

| | Situation | What should happen? |
|---|---|---|
| 31 | The length of a gene does not divide by three. | |
| 32 | A codon contains N. | |

## Duplicates

[The request](requests/P09.md) · [the example](../tasks/P09/example)

| | Situation | What should happen? |
|---|---|---|
| 33 | Two sequences are the same except that one has an N where the other has an A. | |

## Restriction enzymes

[The request](requests/P10.md) · [the example](../tasks/P10/example)

| | Situation | What should happen? |
|---|---|---|
| 34 | The recognition site does not read the same on both strands. Which cuts should be reported? | |

**What important situation have we missed?**

**Is any of these requests something you would never ask for?**
