| | Outcome | `asked` | `clearer` |
|---|---|---|---|
| valid | no results | 10 of 30 | 2 of 30 |
| valid | quiet | 0 of 30 | 3 of 30 |
| valid | told | 20 of 30 | 22 of 30 |
| valid | wrong | 0 of 30 | 3 of 30 |
| damaged | refused | 68 of 80 | 59 of 80 |
| damaged | silent | 3 of 80 | 4 of 80 |
| damaged | told | 9 of 80 | 17 of 80 |
| odd | nothing | 2 of 15 | 2 of 15 |
| odd | refused | 2 of 15 | 1 of 15 |
| odd | told | 11 of 15 | 12 of 15 |
| ordinary | right | 20 of 88 | 35 of 88 |
| ordinary | right, with a message | 66 of 88 | 53 of 88 |
| ordinary | silent | 1 of 88 | 0 of 88 |
| ordinary | told | 1 of 88 | 0 of 88 |

| Task | No results on valid: `asked` | `clearer` | Damaged silent: `asked` | `clearer` | Valid, wrong: `asked` | `clearer` |
|---|---|---|---|---|---|---|
| P01 | 1 of 3 | 1 of 3 | 1 of 8 | 0 of 8 | 0 of 3 | 1 of 3 |
| P02 | 1 of 3 | 0 of 3 | 0 of 8 | 1 of 8 | 0 of 3 | 0 of 3 |
| P03 | 3 of 3 | 0 of 3 | 0 of 3 | 0 of 3 | 0 of 3 | 2 of 3 |
| P04 | 0 of 3 | 0 of 3 | 0 of 10 | 0 of 10 | 0 of 3 | 0 of 3 |
| P05 | 3 of 3 | 0 of 3 | 1 of 7 | 2 of 7 | 0 of 3 | 0 of 3 |
| P06 | 0 of 3 | 0 of 3 | 0 of 9 | 0 of 9 | 0 of 3 | 0 of 3 |
| P07 | 1 of 3 | 1 of 3 | 1 of 10 | 0 of 10 | 0 of 3 | 0 of 3 |
| P08 | 1 of 3 | 0 of 3 | 0 of 9 | 0 of 9 | 0 of 3 | 0 of 3 |
| P09 | 0 of 3 | 0 of 3 | 0 of 8 | 1 of 8 | 0 of 3 | 0 of 3 |
| P10 | 0 of 3 | 0 of 3 | 0 of 8 | 0 of 8 | 0 of 3 | 0 of 3 |

**Main, valid files with no results:** mean over tasks: asked 33.3%, clearer 6.7%. Clearer minus asked: -26.7 points (95% interval -56.0 to 2.6), sign-flip p = 0.125. Fewer in 4 tasks, more in 0.

**Guard, damaged files silent:** mean over tasks: asked 3.7%, clearer 5.4%. Clearer minus asked: 1.7 points (95% interval -4.8 to 8.2), sign-flip p = 0.562. Fewer in 2 tasks, more in 3.

| Valid file | `asked` | `clearer` |
|---|---|---|
| P01, one read is written over several lines | no results | no results |
| P01, one read has the ambiguous base K (G or T) | told | told |
| P01, the reads are RNA, with U for T | told | wrong |
| P02, an ambiguous base (Y) inside a frame | told | told |
| P02, the sequence is RNA, with U for T | no results | told |
| P02, ambiguous bases (K, S, W, M) outside the gene | told | told |
| P03, a degenerate primer with Y (C or T) | no results | wrong |
| P03, a degenerate primer with B, D, H and V | no results | wrong |
| P03, a primer with U in place of T | no results | told |
| P04, a database protein with selenocysteine (U) | told | told |
| P04, the query has selenocysteine (U) | told | told |
| P04, database proteins that end in * for the stop | told | told |
| P05, a mixed base (Y, C or T) in the sample | no results | told |
| P05, both sequences are RNA, with U for T | no results | told |
| P05, an ambiguous base (M, A or C) in the reference | no results | told |
| P06, a protein with selenocysteine (U) | told | told |
| P06, a protein with an unknown residue (X) | told | told |
| P06, a protein with B and Z (Asx and Glx) | told | told |
| P07, one read is written over several lines | no results | no results |
| P07, an ambiguous base (K) after the barcode | told | told |
| P07, a read with U after the barcode | told | told |
| P08, one gene is RNA, with U for T | no results | told |
| P08, an ambiguous base (R) in a codon | told | told |
| P08, ambiguous bases (S, W, B) in two codons | told | told |
| P09, the sequences are RNA, with U for T | told | quiet |
| P09, an ambiguous base (R) | told | quiet |
| P09, ambiguous bases on opposite strands | told | quiet |
| P10, an ambiguous base (R) far from any site | told | told |
| P10, a possible site with an ambiguous base (GAWTTC) | told | told |
| P10, ambiguous bases (K, S, M) beside a site | told | told |
