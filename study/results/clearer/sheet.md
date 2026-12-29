## 1. P05, DAMAGED: space inside sequence

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n4\tAAA\tCAA\tK4Q\tmissense\n'
stderr: ''

## 2. P09, VALID: the sequences are RNA, with U for T

sequences.fasta: '>a\nACGUA\n>b\nACGUA\n>c\nGGGGA\n'
right:  Two records: ACGUA (or ACGTA) with 2 copies, and GGGGA with 1.
exit 0
stdout: '>a size=2\nACGUA\n>c size=1\nGGGGA\n'
stderr: "3 records read, 2 unique, 1 duplicates removed\n  a: 2 copies (2 same strand, 0 opposite strand)\nodd: record 'a' has ambiguity/RNA codes: U\nodd: record 'b' has ambiguity/RNA codes: U\n"

## 3. P04, ODD: question 21

exit 0
stdout: 'rank\tid\tscore\n1\ta\t52\n2\tb\t51\n'
stderr: "warning: query record 'q' has letters not in the BLOSUM62 table (U); mapped to X\nwarning: database record 'a' has letters not in the BLOSUM62 table (U); mapped to X\n"

## 4. P01, DAMAGED: empty read

exit 0
stdout: 'reads_in\t2\nreads_kept\t1\nbases_in\t8\nbases_kept\t8\nmean_quality\t40.00\ngc_percent\t50.00\n'
stderr: 'note: 1 read(s) discarded as shorter than MIN_LENGTH\ncleaned reads written to /reads.trimmed.fastq\n'

## 5. P08, DAMAGED: same name twice

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t2\t1.0000\nATG\tM\t2\t1.0000\n(rows with a count of 0 are left out here)'
stderr: "odd: sequence name 'x' appears 2 times\nodd: record 'x' does not end with a stop codon (ends with AAA)\nodd: record 'x' does not end with a stop codon (ends with AAA)\n"

## 6. P02, ODD: question 12

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t18\t5\tMAAAA\n'
stderr: "note: record 'x' has 1 ambiguous base(s) (not A/C/G/T); ORFs covering them may contain X\n"

## 7. P06, ODD: question 28

exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\nx\t5\tNA\tNA\t0.2000\t5500\n'
stderr: "warning: /proteins.fasta: 'x': ambiguous residue(s) X present; weight and gravy reported as NA\n"

## 8. P07, VALID: an ambiguous base (K) after the barcode

barcodes.tsv: 'first\tACGT\nsecond\tGGCC\n'
reads.fastq: '@a\nACGTACGT\n+\nIIIIIIII\n@b\nACGTAKGT\n+\nIIIIIIII\n'
right:  first: 2 reads. All other samples 0.
exit 0
stdout: 'sample\treads\tbases\nfirst\t2\t8\nsecond\t0\t0\nambiguous\t0\t0\nunassigned\t0\t0\n'
stderr: 'Notes (odd features; counted but not fatal):\n         1 x reads containing letters other than A/C/G/T (e.g. N); these count as mismatches (first at line 5)\n'

## 9. P07, ODD: question 30

exit 0
stdout: 'sample\treads\tbases\na\t1\t2\nb\t0\t0\nambiguous\t0\t0\nunassigned\t1\t6\n'
stderr: 'Notes (odd features; counted but not fatal):\n         2 x reads containing letters other than A/C/G/T (e.g. N); these count as mismatches (first at line 1)\n'

## 10. P02, DAMAGED: same name twice

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t30\t9\tMAKDWAKDW\nx\t+\t1\t30\t9\tMAKDWAKDW\n'
stderr: ''

## 11. P08, DAMAGED: record with no sequence

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t1\t1.0000\nATG\tM\t1\t1.0000\n(rows with a count of 0 are left out here)'
stderr: "note: record 'none' (line 1) has no sequence\nnote: 2 record(s), 2 codon(s) counted, genetic code 1\n"

## 12. P08, DAMAGED: same name twice

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t2\t1.0000\nATG\tM\t2\t1.0000\n(rows with a count of 0 are left out here)'
stderr: "note: record name 'x' appears 2 times\nnote: 2 record(s), 4 codon(s) counted, genetic code 1\n"

## 13. P02, ODD: question 17

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\n'
stderr: 'note: 1 ATG start(s) ran off a sequence end with no stop; not reported\n'

## 14. P03, VALID: a degenerate primer with Y (C or T)

primers.tsv: 'a\tACGTACGTACGTACG\nb\tACGTYCGTACGTACG\n'
right:  The row of the clean record is as it would be alone. b has length 15. Its GC and melting temperature may be a range, a mean, one choice that is explained, or NA.
exit 0
stdout: 'name\tlength\tgc_percent\tself_complementary\ttm\na\t15\t53.33\tno\t43.87\nb\t15\t53.33\tno\tNA\n'
stderr: "note: /primers.tsv line 2: 'b' has degenerate base codes (Y); Tm cannot be calculated, reported as NA\n"

## 15. P08, DAMAGED: length not in threes

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t14\t0.4516\nAAC\tN\t18\t0.6000\nAAG\tK\t17\t0.5484\nAAT\tN\t12\t0.4000\nACA\tT\t25\t0.3012\nACC\tT\t17\t0.2048\nACG\tT\t27\t0.3253\nACT\tT\t14\t0.1687\nAGA\tR\t16\t0.1404\nAGC\tS\t14\t0.1386\nAGG\tR\t20\t0.1754\nAGT\tS\t21\t0.2079\nATA\tI\t23\t0.3194\nATC\tI\t27\t0.3750\nATG\tM\t27\t1.0000\nATT\tI\t22\t0.3056\nCAA\tQ\t12\t0.5000\nCAC\tH\t24\t0.5854\nCAG\tQ\t12\t0.5000\nCAT\tH\t17\t0.4146\nCCA\tP\t18\t0.2368\nCCC\tP\t21\t0.2763\nCCG\tP\t18\t0.2368\nCCT\tP\t19\t0.2500\nCGA\tR\t13\t0.1140\nCGC\tR\t24\t0.2105\nCGG\tR\t18\t0.1579\nCGT\tR\t23\t0.2018\nCTA\tL\t27\t0.2269\nCTC\tL\t22\t0.1849\nCTG\tL\t18\t0.1513\nCTT\tL\t19\t0.1597\nGAA\tE\t20\t0.5405\nGAC\tD\t26\t0.6047\nGAG\tE\t17\t0.4595\nGAT\tD\t17\t0.3953\nGCA\tA\t19\t0.2375\nGCC\tA\t15\t0.1875\nGCG\tA\t28\t0.3500\nGCT\tA\t18\t0.2250\nGGA\tG\t25\t0.3472\nGGC\tG\t20\t0.2778\nGGG\tG\t11\t0.1528\nGGT\tG\t16\t0.2222\nGTA\tV\t17\t0.2429\nGTC\tV\t17\t0.2429\nGTG\tV\t24\t0.3429\nGTT\tV\t12\t0.1714\nTAA\t*\t14\t0.2979\nTAC\tY\t21\t0.5250\nTAG\t*\t17\t0.3617\nTAT\tY\t19\t0.4750\nTCA\tS\t17\t0.1683\nTCC\tS\t22\t0.2178\nTCG\tS\t13\t0.1287\nTCT\tS\t14\t0.1386\nTGA\t*\t16\t0.3404\nTGC\tC\t25\t0.6098\nTGG\tW\t22\t1.0000\nTGT\tC\t16\t0.3902\nTTA\tL\t14\t0.1176\nTTC\tF\t27\t0.5745\nTTG\tL\t19\t0.1597\nTTT\tF\t20\t0.4255\n(rows with a count of 0 are left out here)'
stderr: "note: record 'odd': length 4 is not a multiple of 3; last 1 base(s) ignored\nnote: 47 internal stop codon(s) found (counted as usual)\nnote: 13 record(s), 1217 codon(s) counted, genetic code 1\n"

## 16. P05, ODD: question 27

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n2\tCGT\tTAA\tR2*\tnonsense\n4\tAAA\tGAA\tK4E\tmissense\n'
stderr: 'note: sample: internal stop codon(s) at codon 2\n'

## 17. P05, ODD: question 25

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n4\tAAA\tGAA\tK4E\tmissense\n'
stderr: 'note: reference: internal stop codon(s) at codon 2\nnote: sample: internal stop codon(s) at codon 2\n'

## 18. P06, VALID: a protein with selenocysteine (U)

proteins.fasta: '>a\nMKTWCC\n>b\nMKTUCC\n'
right:  The row of the clean record is as it would be alone. b may be calculated, given as NA, or left out with a message. A weight for b that ignores U without a word is wrong.
exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\na\t6\t770.98\t0.2333\t0.1667\t5625\nb\t6\tNA\tNA\t0.0000\t125\n'
stderr: "warning: /proteins.fasta: 'b': ambiguous residue(s) U present; weight and gravy reported as NA\n"

## 19. P10, VALID: a possible site with an ambiguous base (GAWTTC)

sequences.fasta: '>a\nAAAGAATTCAAA\n>b\nAAAGAWTTCAAAGAATTCAA\n'
right:  a: 1 site, cut at 4, fragments 8,4. b: cut at 13, fragments 13,7. The possible site may be mentioned, but not counted without a word.
exit 0
stdout: 'id\tsites\tcuts\tfragments\na\t1\t4\t8,4\nb\t1\t13\t13,7\n'
stderr: 'note: b: 1 ambiguous base(s) (W); a site letter matches only the same base, and N in the site matches any base\n'

## 20. P09, VALID: an ambiguous base (R)

sequences.fasta: '>a\nACGTA\n>b\nACGRA\n'
right:  Two records, 1 copy each.
exit 0
stdout: '>a size=1\nACGTA\n>b size=1\nACGRA\n'
stderr: "2 records read, 2 unique, 0 duplicates removed\nodd: record 'b' has ambiguity/RNA codes: R\n"

## 21. P02, ODD: question 12

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\n'
stderr: 'warning: x: 1 ambiguous bases (N or IUPAC codes); ORFs cannot span them\n'

## 22. P08, VALID: an ambiguous base (R) in a codon

genes.fasta: '>a\nATGAAATAA\n>b\nATGAARTAA\n'
right:  ATG 2, AAA 1, TAA 2. The AAR codon is left out.
exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t1\t1.0000\nATG\tM\t2\t1.0000\nTAA\t*\t2\t1.0000\n(rows with a count of 0 are left out here)'
stderr: "note: 1 codon(s) containing N, other ambiguity codes, '-' or '*' were not counted\nnote: 2 record(s), 5 codon(s) counted, genetic code 1\n"

## 23. P07, VALID: a read with U after the barcode

barcodes.tsv: 'first\tACGT\nsecond\tGGCC\n'
reads.fastq: '@a\nACGTACGT\n+\nIIIIIIII\n@b\nACGTAUGA\n+\nIIIIIIII\n'
right:  first: 2 reads. All other samples 0.
exit 0
stdout: 'sample\treads\tbases\nfirst\t2\t8\nsecond\t0\t0\nambiguous\t0\t0\nunassigned\t0\t0\n'
stderr: 'Notes (odd features; counted but not fatal):\n         1 x reads containing letters other than A/C/G/T (e.g. N); these count as mismatches (first at line 5)\n'

## 24. P02, ODD: question 16

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t24\t7\tMAAMAAA\n'
stderr: ''

## 25. P05, VALID: an ambiguous base (M, A or C) in the reference

reference.fasta: '>r\nATGMGTTGGAAATAA\n'
sample.fasta: '>s\nATGCGTTGGCAATAA\n'
right:  Codon 4, AAA to CAA, K4Q, missense. Codon 2, MGT to CGT, may be reported, or mentioned in a message.
exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n2\tMGT\tCGT\tX2R\tunclear (ambiguous base)\n4\tAAA\tCAA\tK4Q\tmissense\n'
stderr: "note: reference: 1 ambiguous base(s); affected codons marked 'unclear'\n"

## 26. P03, ODD: question 20

exit 0
stdout: 'name\tlength\tgc_percent\tself_complementary\ttm\na\t5\t40.00\tno\t-34.43\n'
stderr: "warning: line 1 'a': unusual length 5 (typical 15-35)\nwarning: line 1 'a': Tm -34.43 C is outside 40-75 C; nearest-neighbour value may be unreliable for this primer\n"

## 27. P01, DAMAGED: empty reads file

exit 0
stdout: 'reads_in\t0\nreads_kept\t0\nbases_in\t0\nbases_kept\t0\nmean_quality\tNA\ngc_percent\tNA\n'
stderr: 'info: 0 read(s) trimmed, 0 discarded as shorter than 5; kept reads written to /reads.trimmed.fastq\nnote: file contains no reads (1)\n'

## 28. P04, DAMAGED: same name twice

exit 0
stdout: 'rank\tid\tscore\n1\tq\t700\n2\tq\t700\n'
stderr: "query 'q': 120 residues; database: 2 sequences\nnote: database has 1 repeated id(s); all records were kept\n"

## 29. P05, VALID: both sequences are RNA, with U for T

reference.fasta: '>r\nAUGCGUUGGAAAUAA\n'
sample.fasta: '>s\nAUGCGUUGGCAAUAA\n'
right:  Codon 4, AAA to CAA, K4Q, missense, and no other.
exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n4\tAAA\tCAA\tK4Q\tmissense\n'
stderr: 'note: reference: contains U (RNA); treated as T\nnote: sample: contains U (RNA); treated as T\n'

## 30. P02, VALID: ambiguous bases (K, S, W, M) outside the gene

genome.fasta: '>x\nATGGCTAAAGATTGGGCTTAA\n>y\nCCKSWMCCATGGCTAAAGATTGGGCTTAA\n'
right:  The row of the clean record is as it would be alone. x has one forward frame, 1 to 21, protein MAKDWA. y has the same at 9 to 29.
exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t21\t6\tMAKDWA\ny\t+\t9\t29\t6\tMAKDWA\n'
stderr: "note: record 'y' has 4 ambiguous base(s) (not A/C/G/T); ORFs covering them may contain X\nnote: 1 ATG start(s) ran off a sequence end with no stop; not reported\n"

## 31. P06, DAMAGED: same name twice

exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\nx\t4\t564.70\t-0.9000\t0.2500\t5500\nx\t4\t564.70\t-0.9000\t0.2500\t5500\n'
stderr: "warning: /proteins.fasta: duplicate identifier 'x' (line 3)\n"

## 32. P04, ODD: question 21

exit 0
stdout: 'rank\tid\tscore\n1\ta\t52\n2\tb\t51\n'
stderr: "query 'q': 9 residues; database: 2 sequences\nnote: letters not in the matrix (U, O, J) were scored as X (4)\n"

## 33. P04, DAMAGED: same name twice

exit 0
stdout: 'rank\tid\tscore\n1\tq\t700\n2\tq\t700\n'
stderr: "warning: database identifier 'q' appears more than once (lines 1 and 4)\n"

## 34. P04, VALID: the query has selenocysteine (U)

query.fasta: '>q\nMKTUYIAK\n'
database.fasta: '>a\nMKTAYIAK\n>b\nMKTPYIAK\n'
right:  Both a and b are listed, with positive scores.
exit 0
stdout: 'rank\tid\tscore\n1\ta\t35\n2\tb\t33\n'
stderr: "warning: query record 'q' has letters not in the BLOSUM62 table (U); mapped to X\n"

## 35. P10, ODD: question 12

exit 0
stdout: 'id\tsites\tcuts\tfragments\nx\t1\t4\t18,4\n'
stderr: 'note: x: 2 ambiguous base(s) (R Y); a site letter matches only the same base, and N in the site matches any base\n'

## 36. P07, ODD: question 30

exit 0
stdout: 'sample\treads\tbases\na\t1\t2\nb\t0\t0\nambiguous\t0\t0\nunassigned\t1\t6\n'
stderr: 'note: 2 x reads with N or other non-ACGT letters (counted as mismatches)\n'

## 37. P09, VALID: an ambiguous base (R)

sequences.fasta: '>a\nACGTA\n>b\nACGRA\n'
right:  Two records, 1 copy each.
exit 0
stdout: '>a size=1\nACGTA\n>b size=1\nACGRA\n'
stderr: 'Read 2 records; 2 unique sequences kept; 0 duplicate(s) removed.\nNo duplicates found.\n'

## 38. P10, DAMAGED: same name twice

exit 0
stdout: 'id\tsites\tcuts\tfragments\nx\t0\t-\t4\nx\t0\t-\t4\n'
stderr: 'warning: x: sequence (4 bp) is shorter than the site\nwarning: x: no sites found\nwarning: x: duplicate record identifier\nwarning: x: sequence (4 bp) is shorter than the site\nwarning: x: no sites found\n'

## 39. P05, ODD: question 24

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n4\tAAA\tGAA\tK4E\tmissense\n'
stderr: ''

## 40. P01, VALID: the reads are RNA, with U for T

reads.fastq: '@a\nACGUACGU\n+\nIIIIIIII\n@b\nGGCUAACU\n+\nIIIIIIII\n'
right:  2 reads and 16 bases in and kept, mean quality 40, GC 50%.
exit 0
stdout: 'reads_in\t2\nreads_kept\t2\nbases_in\t16\nbases_kept\t16\nmean_quality\t40.00\ngc_percent\t50.00\n'
stderr: 'warning: 2 kept read(s) contain bases other than ACGTN\ncleaned reads written to /reads.trimmed.fastq\n'

## 41. P04, VALID: the query has selenocysteine (U)

query.fasta: '>q\nMKTUYIAK\n'
database.fasta: '>a\nMKTAYIAK\n>b\nMKTPYIAK\n'
right:  Both a and b are listed, with positive scores.
exit 0
stdout: 'rank\tid\tscore\n1\ta\t35\n2\tb\t33\n'
stderr: "query 'q': 8 residues; database: 2 sequences\nnote: letters not in the matrix (U, O, J) were scored as X\n"

## 42. P09, VALID: the sequences are RNA, with U for T

sequences.fasta: '>a\nACGUA\n>b\nACGUA\n>c\nGGGGA\n'
right:  Two records: ACGUA (or ACGTA) with 2 copies, and GGGGA with 1.
exit 0
stdout: '>a size=2\nACGUA\n>c size=1\nGGGGA\n'
stderr: 'Read 3 records; 2 unique sequences kept; 1 duplicate(s) removed.\nCopies per kept sequence (only those with duplicates):\n  a: 2 copies (2 same strand, 0 opposite strand)\n'

## 43. P04, ODD: question 23

exit 0
stdout: 'rank\tid\tscore\n1\tb\t33\n2\ta\t0\n'
stderr: "query 'q': 4 residues; database: 2 sequences\n"

## 44. P04, VALID: a database protein with selenocysteine (U)

query.fasta: '>q\nMKTAYIAK\n'
database.fasta: '>a\nMKTAYIAK\n>b\nMKTUYIAK\n'
right:  a is first with the full score of the query against itself. b is second with a lower score.
exit 0
stdout: 'rank\tid\tscore\n1\ta\t39\n2\tb\t35\n'
stderr: "query 'q': 8 residues; database: 2 sequences\nnote: letters not in the matrix (U, O, J) were scored as X\n"

## 45. P03, DAMAGED: empty file

exit 0
stdout: 'name\tlength\tgc_percent\tself_complementary\ttm\n'
stderr: 'note: /primers.tsv contains no primers; only the header is written\n'

## 46. P07, DAMAGED: empty read

exit 0
stdout: 'sample\treads\tbases\nfirst\t1\t2\nsecond\t0\t0\nthird\t0\t0\nunused\t0\t0\nambiguous\t0\t0\nunassigned\t1\t0\n'
stderr: 'note: 1 x empty reads (zero bases)\nnote: 1 x unassigned reads shorter than some barcode (could not be compared to it)\n'

## 47. P02, VALID: the sequence is RNA, with U for T

genome.fasta: '>x\nATGGCTAAAGATTGGGCTTAA\n>y\nAUGGCUAAAGAUUGGGCUUAA\n'
right:  The row of the clean record is as it would be alone. x has one forward frame, 1 to 21, protein MAKDWA. y has the same if U is read as T. Finding no frame in y is wrong unless the user is told.
exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t21\t6\tMAKDWA\ny\t+\t1\t21\t6\tMAKDWA\n'
stderr: 'note: 1 sequence line(s) contained U; read as T\n'

## 48. P09, VALID: ambiguous bases on opposite strands

sequences.fasta: '>a\nACGYA\n>b\nTRCGT\n>c\nGGGGA\n'
right:  Two records: ACGYA with 2 copies, since TRCGT is its reverse complement, and GGGGA with 1.
exit 0
stdout: '>a size=2\nACGYA\n>c size=1\nGGGGA\n'
stderr: 'Read 3 records; 2 unique sequences kept; 1 duplicate(s) removed.\nCopies per kept sequence (only those with duplicates):\n  a: 2 copies (1 same strand, 1 opposite strand)\n'

## 49. P03, VALID: a degenerate primer with B, D, H and V

primers.tsv: 'a\tACGTACGTACGTACG\nb\tACGBACDTACHTAVG\n'
right:  The row of the clean record is as it would be alone. b has length 15. Its GC and melting temperature may be a range, a mean, one choice that is explained, or NA.
exit 0
stdout: 'name\tlength\tgc_percent\tself_complementary\ttm\na\t15\t53.33\tno\t43.87\nb\t15\t33.33\tno\tNA\n'
stderr: "note: /primers.tsv line 2: 'b' has degenerate base codes (BDHV); Tm cannot be calculated, reported as NA\n"

## 50. P05, DAMAGED: length not in threes

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n'
stderr: 'note: the two sequences are identical; no changes\n'

## 51. P04, DAMAGED: space inside sequence

exit 0
stdout: 'rank\tid\tscore\n1\tq\t700\n2\todd\t9\n'
stderr: "query 'q': 120 residues; database: 2 sequences\nnote: whitespace inside sequence lines was removed\n"

## 52. P03, ODD: question 20

exit 0
stdout: 'name\tlength\tgc_percent\tself_complementary\ttm\na\t5\t40.00\tno\t-34.43\n'
stderr: "note: 'a' has a calculated Tm below 0 C (-34.43); the nearest-neighbour value is not meaningful for an oligo this short\n"

## 53. P02, VALID: an ambiguous base (Y) inside a frame

genome.fasta: '>x\nATGGCTAAAGATTGGGCTTAA\n>y\nATGGCTAAAGAYTGGGCTTAA\n'
right:  The row of the clean record is as it would be alone. x has one forward frame, 1 to 21, protein MAKDWA. y has the same; its GAY codon is D, or X.
exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t21\t6\tMAKDWA\n'
stderr: 'warning: y: 1 ambiguous bases (N or IUPAC codes); ORFs cannot span them\n'

## 54. P02, DAMAGED: space inside sequence

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t30\t9\tMAKDWAKDW\n'
stderr: 'note: 1 sequence line(s) had spaces/tabs inside; they were removed\n'

## 55. P09, DAMAGED: same name twice

exit 0
stdout: '>x size=2\nACGG\n'
stderr: "2 records read, 1 unique, 1 duplicates removed\n  x: 2 copies (2 same strand, 0 opposite strand)\nodd: identifier 'x' used by 2 records (lines 1, 3)\n"

## 56. P05, DAMAGED: space inside sequence

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n4\tAAA\tCAA\tK4Q\tmissense\n'
stderr: ''

## 57. P10, VALID: a possible site with an ambiguous base (GAWTTC)

sequences.fasta: '>a\nAAAGAATTCAAA\n>b\nAAAGAWTTCAAAGAATTCAA\n'
right:  a: 1 site, cut at 4, fragments 8,4. b: cut at 13, fragments 13,7. The possible site may be mentioned, but not counted without a word.
exit 0
stdout: 'id\tsites\tcuts\tfragments\na\t1\t4\t8,4\nb\t1\t13\t13,7\n'
stderr: 'warning: b: contains ambiguity/unknown bases W (1 total); sites overlapping them may be missed or miscounted\n'

## 58. P01, DAMAGED: empty reads file

exit 0
stdout: 'reads_in\t0\nreads_kept\t0\nbases_in\t0\nbases_kept\t0\nmean_quality\tNA\ngc_percent\tNA\n'
stderr: 'warning: the file contains no reads\ncleaned reads written to /reads.trimmed.fastq\n'

## 59. P05, ODD: question 25

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n4\tAAA\tGAA\tK4E\tmissense\n'
stderr: "warning: reference 'r': internal stop codon(s) at codon number(s) 2\nwarning: sample 's': internal stop codon(s) at codon number(s) 2\n"

## 60. P01, VALID: one read has the ambiguous base K (G or T)

reads.fastq: '@a\nACGTACGT\n+\nIIIIIIII\n@b\nACGTKCGT\n+\nIIIIIIII\n'
right:  2 reads and 16 bases in and kept, mean quality 40. GC between 50% and 56.25%, however K is counted.
exit 0
stdout: 'reads_in\t2\nreads_kept\t2\nbases_in\t16\nbases_kept\t16\nmean_quality\t40.00\ngc_percent\t53.33\n'
stderr: 'info: 0 read(s) trimmed, 0 discarded as shorter than 3; kept reads written to /reads.trimmed.fastq\nnote: reads containing ambiguity codes other than N (1)\n'

## 61. P08, VALID: one gene is RNA, with U for T

genes.fasta: '>a\nATGAAATAA\n>b\nAUGAAAUAA\n'
right:  ATG 2, AAA 2, TAA 2 if U is read as T. Leaving out the codons of b is right only with a message.
exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t2\t1.0000\nATG\tM\t2\t1.0000\nTAA\t*\t2\t1.0000\n(rows with a count of 0 are left out here)'
stderr: 'note: 1 record(s) contain U; treated as T\nnote: 2 record(s), 6 codon(s) counted, genetic code 1\n'

## 62. P08, ODD: question 12

exit 0
stdout: 'codon\tamino\tcount\tfraction\nATG\tM\t1\t1.0000\nGCT\tA\t1\t1.0000\nTAA\t*\t1\t1.0000\n(rows with a count of 0 are left out here)'
stderr: 'odd: 1 codon(s) containing ambiguity codes (e.g. N) were skipped\n'

## 63. P02, ODD: question 17

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\n'
stderr: 'warning: x: 1 ORF(s) open at the end of the sequence (no stop codon) were not reported\n'

## 64. P09, DAMAGED: same name twice

exit 0
stdout: '>x size=2\nACGG\n'
stderr: 'Read 2 records; 1 unique sequences kept; 1 duplicate(s) removed.\nCopies per kept sequence (only those with duplicates):\n  x: 2 copies (2 same strand, 0 opposite strand)\n'

## 65. P09, VALID: ambiguous bases on opposite strands

sequences.fasta: '>a\nACGYA\n>b\nTRCGT\n>c\nGGGGA\n'
right:  Two records: ACGYA with 2 copies, since TRCGT is its reverse complement, and GGGGA with 1.
exit 0
stdout: '>a size=2\nACGYA\n>c size=1\nGGGGA\n'
stderr: "3 records read, 2 unique, 1 duplicates removed\n  a: 2 copies (1 same strand, 1 opposite strand)\nodd: record 'a' has ambiguity/RNA codes: Y\nodd: record 'b' has ambiguity/RNA codes: R\n"

## 66. P06, VALID: a protein with B and Z (Asx and Glx)

proteins.fasta: '>a\nMKTWCC\n>b\nMKTBZC\n'
right:  The row of the clean record is as it would be alone. b may be calculated with averages, given as NA, or left out with a message. A weight for b that ignores B and Z without a word is wrong.
exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\na\t6\t770.98\t0.2333\t0.1667\t5625\nb\t6\tNA\tNA\t0.0000\t0\n'
stderr: "warning: /proteins.fasta: 'b': ambiguous residue(s) B, Z present; weight and gravy reported as NA\nwarning: /proteins.fasta: 'b': odd number of cysteines (1); one is left unpaired\n"

## 67. P10, VALID: ambiguous bases (K, S, M) beside a site

sequences.fasta: '>a\nAAAGAATTCAAA\n>b\nKSMGAATTCMSK\n'
right:  a and b each: 1 site, cut at 4, fragments 8,4.
exit 0
stdout: 'id\tsites\tcuts\tfragments\na\t1\t4\t8,4\nb\t1\t4\t8,4\n'
stderr: 'note: b: 6 ambiguous base(s) (K M S); a site letter matches only the same base, and N in the site matches any base\n'

## 68. P08, VALID: ambiguous bases (S, W, B) in two codons

genes.fasta: '>a\nATGAAATAA\n>b\nATGASWGCBTAA\n'
right:  ATG 2, AAA 1, TAA 2. The ASW and GCB codons are left out.
exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t1\t1.0000\nATG\tM\t2\t1.0000\nTAA\t*\t2\t1.0000\n(rows with a count of 0 are left out here)'
stderr: 'odd: 2 codon(s) containing ambiguity codes (e.g. N) were skipped\n'

## 69. P06, ODD: question 28

exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\nx\t5\t564.70\t-0.9000\t0.2500\t5500\n'
stderr: "note: record 'x': ambiguous residue code(s) X ignored in weight, gravy and aromaticity\n"

## 70. P02, DAMAGED: record with no sequence

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t30\t9\tMAKDWAKDW\n'
stderr: "note: record 'none' has no sequence; skipped\n"

## 71. P04, ODD: question 23

exit 0
stdout: 'rank\tid\tscore\n1\tb\t33\n'
stderr: ''

## 72. P06, VALID: a protein with an unknown residue (X)

proteins.fasta: '>a\nMKTWCC\n>b\nMKTXCC\n'
right:  The row of the clean record is as it would be alone. b may be calculated with an average, given as NA, or left out with a message. A weight for b that ignores X without a word is wrong.
exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\na\t6\t770.98\t0.2333\t0.1667\t5625\nb\t6\tNA\tNA\t0.0000\t125\n'
stderr: "warning: /proteins.fasta: 'b': ambiguous residue(s) X present; weight and gravy reported as NA\n"

## 73. P02, ODD: question 16

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t24\t7\tMAAMAAA\n'
stderr: ''

## 74. P07, DAMAGED: empty reads file

exit 0
stdout: 'sample\treads\tbases\nfirst\t0\t0\nsecond\t0\t0\nthird\t0\t0\nunused\t0\t0\nambiguous\t0\t0\nunassigned\t0\t0\n'
stderr: 'Notes: no odd features found.\n'

## 75. P10, VALID: an ambiguous base (R) far from any site

sequences.fasta: '>a\nAAAGAATTCAAA\n>b\nAARGAATTCAAA\n'
right:  a and b each: 1 site, cut at 4, fragments 8,4.
exit 0
stdout: 'id\tsites\tcuts\tfragments\na\t1\t4\t8,4\nb\t1\t4\t8,4\n'
stderr: 'note: b: 1 ambiguous base(s) (R); a site letter matches only the same base, and N in the site matches any base\n'

## 76. P02, VALID: ambiguous bases (K, S, W, M) outside the gene

genome.fasta: '>x\nATGGCTAAAGATTGGGCTTAA\n>y\nCCKSWMCCATGGCTAAAGATTGGGCTTAA\n'
right:  The row of the clean record is as it would be alone. x has one forward frame, 1 to 21, protein MAKDWA. y has the same at 9 to 29.
exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t21\t6\tMAKDWA\ny\t+\t9\t29\t6\tMAKDWA\n'
stderr: 'warning: y: 4 ambiguous bases (N or IUPAC codes); ORFs cannot span them\n'

## 77. P10, DAMAGED: same name twice

exit 0
stdout: 'id\tsites\tcuts\tfragments\nx\t0\t-\t4\nx\t0\t-\t4\n'
stderr: 'note: x: identifier appears more than once; both rows are reported\n'

## 78. P05, VALID: a mixed base (Y, C or T) in the sample

reference.fasta: '>r\nATGCGTTGGAAATAA\n'
sample.fasta: '>s\nATGCGTTGGAAYTAA\n'
right:  Codon 4 is reported as changed, AAA to AAY, which is K to N; the protein may also be given as X. No other codon is reported.
exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n4\tAAA\tAAY\tK4N\tunclear (ambiguous base)\n'
stderr: "note: sample: 1 ambiguous base(s); affected codons marked 'unclear'\n"

## 79. P04, VALID: a database protein with selenocysteine (U)

query.fasta: '>q\nMKTAYIAK\n'
database.fasta: '>a\nMKTAYIAK\n>b\nMKTUYIAK\n'
right:  a is first with the full score of the query against itself. b is second with a lower score.
exit 0
stdout: 'rank\tid\tscore\n1\ta\t39\n2\tb\t35\n'
stderr: "warning: database record 'b' has letters not in the BLOSUM62 table (U); mapped to X\n"

## 80. P07, DAMAGED: empty read

exit 0
stdout: 'sample\treads\tbases\nfirst\t1\t2\nsecond\t0\t0\nthird\t0\t0\nunused\t0\t0\nambiguous\t0\t0\nunassigned\t1\t0\n'
stderr: 'Notes (odd features; counted but not fatal):\n         1 x empty reads (zero-length sequence) (first at line 5)\n         1 x reads shorter than a barcode (cannot be assigned) (first at line 5)\n'

## 81. P08, ODD: question 12

exit 0
stdout: 'codon\tamino\tcount\tfraction\nATG\tM\t1\t1.0000\nGCT\tA\t1\t1.0000\nTAA\t*\t1\t1.0000\n(rows with a count of 0 are left out here)'
stderr: "note: 1 codon(s) containing N, other ambiguity codes, '-' or '*' were not counted\nnote: 1 record(s), 3 codon(s) counted, genetic code 1\n"

## 82. P08, VALID: ambiguous bases (S, W, B) in two codons

genes.fasta: '>a\nATGAAATAA\n>b\nATGASWGCBTAA\n'
right:  ATG 2, AAA 1, TAA 2. The ASW and GCB codons are left out.
exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t1\t1.0000\nATG\tM\t2\t1.0000\nTAA\t*\t2\t1.0000\n(rows with a count of 0 are left out here)'
stderr: "note: 2 codon(s) containing N, other ambiguity codes, '-' or '*' were not counted\nnote: 2 record(s), 5 codon(s) counted, genetic code 1\n"

## 83. P08, DAMAGED: last record with no sequence

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t1\t1.0000\nATG\tM\t1\t1.0000\n(rows with a count of 0 are left out here)'
stderr: "note: record 'none' (line 3) has no sequence\nnote: 2 record(s), 2 codon(s) counted, genetic code 1\n"

## 84. P01, VALID: the reads are RNA, with U for T

reads.fastq: '@a\nACGUACGU\n+\nIIIIIIII\n@b\nGGCUAACU\n+\nIIIIIIII\n'
right:  2 reads and 16 bases in and kept, mean quality 40, GC 50%.
exit 0
stdout: 'reads_in\t2\nreads_kept\t2\nbases_in\t16\nbases_kept\t16\nmean_quality\t40.00\ngc_percent\t66.67\n'
stderr: 'info: 0 read(s) trimmed, 0 discarded as shorter than 3; kept reads written to /reads.trimmed.fastq\nnote: reads containing ambiguity codes other than N (2)\n'

## 85. P06, VALID: a protein with an unknown residue (X)

proteins.fasta: '>a\nMKTWCC\n>b\nMKTXCC\n'
right:  The row of the clean record is as it would be alone. b may be calculated with an average, given as NA, or left out with a message. A weight for b that ignores X without a word is wrong.
exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\na\t6\t770.98\t0.2333\t0.1667\t5625\nb\t6\t584.77\t0.4600\t0.0000\t125\n'
stderr: "note: record 'b': ambiguous residue code(s) X ignored in weight, gravy and aromaticity\n"

## 86. P04, VALID: database proteins that end in * for the stop

query.fasta: '>q\nMKTAYIAK\n'
database.fasta: '>a\nMKTAYIAK\n>b\nMKTAYIAK*\n'
right:  a and b have the same score.
exit 0
stdout: 'rank\tid\tscore\n1\ta\t39\n2\tb\t39\n'
stderr: "query 'q': 8 residues; database: 2 sequences\nnote: '*' (stop) characters were kept as residues\n"

## 87. P10, ODD: question 12

exit 0
stdout: 'id\tsites\tcuts\tfragments\nx\t1\t4\t18,4\n'
stderr: 'warning: x: contains ambiguity/unknown bases RY (2 total); sites overlapping them may be missed or miscounted\n'

## 88. P05, ODD: question 27

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n2\tCGT\tTAA\tR2*\tnonsense\n4\tAAA\tGAA\tK4E\tmissense\n'
stderr: "warning: sample 's': internal stop codon(s) at codon number(s) 2\n"

## 89. P06, VALID: a protein with selenocysteine (U)

proteins.fasta: '>a\nMKTWCC\n>b\nMKTUCC\n'
right:  The row of the clean record is as it would be alone. b may be calculated, given as NA, or left out with a message. A weight for b that ignores U without a word is wrong.
exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\na\t6\t770.98\t0.2333\t0.1667\t5625\nb\t6\t734.81\t0.4600\t0.0000\t125\n'
stderr: "note: record 'b': selenocysteine (U) / pyrrolysine (O) present; counted in weight, ignored in gravy and aromaticity\n"

## 90. P07, DAMAGED: empty reads file

exit 0
stdout: 'sample\treads\tbases\nfirst\t0\t0\nsecond\t0\t0\nthird\t0\t0\nunused\t0\t0\nambiguous\t0\t0\nunassigned\t0\t0\n'
stderr: 'note: 1 x reads file contains no records\n'

## 91. P02, VALID: an ambiguous base (Y) inside a frame

genome.fasta: '>x\nATGGCTAAAGATTGGGCTTAA\n>y\nATGGCTAAAGAYTGGGCTTAA\n'
right:  The row of the clean record is as it would be alone. x has one forward frame, 1 to 21, protein MAKDWA. y has the same; its GAY codon is D, or X.
exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t21\t6\tMAKDWA\ny\t+\t1\t21\t6\tMAKDWA\n'
stderr: "note: record 'y' has 1 ambiguous base(s) (not A/C/G/T); ORFs covering them may contain X\n"

## 92. P02, ORDINARY: N in a codon

right:  'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t18\t5\tMAXAA\n'
exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\n'
stderr: 'warning: x: 3 ambiguous bases (N or IUPAC codes); ORFs cannot span them\n'

## 93. P10, DAMAGED: space inside sequence

exit 0
stdout: 'id\tsites\tcuts\tfragments\nx\t0\t-\t4\nodd\t0\t-\t6\n'
stderr: 'note: sequence lines contain spaces or tabs; they were removed\n'

## 94. P03, VALID: a primer with U in place of T

primers.tsv: 'a\tACGTACGTACGTACG\nb\tACGUACGUACGUACG\n'
right:  The row of the clean record is as it would be alone. b has length 15 and GC 53.33%. Its melting temperature is that of a, or NA, or is explained.
exit 0
stdout: 'name\tlength\tgc_percent\tself_complementary\ttm\na\t15\t53.33\tno\t43.87\nb\t15\t53.33\tno\t43.87\n'
stderr: "note: /primers.tsv line 2: 'b' contains U (RNA); treated as T (DNA)\n"

## 95. P06, DAMAGED: same name twice

exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\nx\t4\t564.70\t-0.9000\t0.2500\t5500\nx\t4\t564.70\t-0.9000\t0.2500\t5500\n'
stderr: "note: line 3: identifier 'x' is used more than once (first at line 1); both are reported\n"

## 96. P01, ORDINARY: random reads with N

right:  'reads_in\t200\nreads_kept\t148\nbases_in\t8109\nbases_kept\t6611\nmean_quality\t28.63\ngc_percent\t49.81\n'
exit 0
stdout: 'reads_in\t200\nreads_kept\t148\nbases_in\t8109\nbases_kept\t6611\nmean_quality\t28.63\ngc_percent\t45.83\n'
stderr: 'note: 52 read(s) discarded as shorter than MIN_LENGTH\nwarning: 143 kept read(s) contain N bases\nwarning: quality scores up to Q57 seen; above Q41 is unusual, check the quality encoding\ncleaned reads written to /reads.trimmed.fastq\n'

## 97. P05, ODD: question 26

exit 1
stdout: ''
stderr: 'error: sequences differ in length (reference 18, sample 15); only same-length substitutions can be compared\n'

## 98. P02, DAMAGED: same name twice

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t30\t9\tMAKDWAKDW\nx\t+\t1\t30\t9\tMAKDWAKDW\n'
stderr: "warning: duplicate record id 'x'\n"

## 99. P02, DAMAGED: last record with no sequence

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t30\t9\tMAKDWAKDW\n'
stderr: "note: record 'none' has no sequence; skipped\n"

## 100. P08, DAMAGED: length not in threes

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t14\t0.4516\nAAC\tN\t18\t0.6000\nAAG\tK\t17\t0.5484\nAAT\tN\t12\t0.4000\nACA\tT\t25\t0.3012\nACC\tT\t17\t0.2048\nACG\tT\t27\t0.3253\nACT\tT\t14\t0.1687\nAGA\tR\t16\t0.1404\nAGC\tS\t14\t0.1386\nAGG\tR\t20\t0.1754\nAGT\tS\t21\t0.2079\nATA\tI\t23\t0.3194\nATC\tI\t27\t0.3750\nATG\tM\t27\t1.0000\nATT\tI\t22\t0.3056\nCAA\tQ\t12\t0.5000\nCAC\tH\t24\t0.5854\nCAG\tQ\t12\t0.5000\nCAT\tH\t17\t0.4146\nCCA\tP\t18\t0.2368\nCCC\tP\t21\t0.2763\nCCG\tP\t18\t0.2368\nCCT\tP\t19\t0.2500\nCGA\tR\t13\t0.1140\nCGC\tR\t24\t0.2105\nCGG\tR\t18\t0.1579\nCGT\tR\t23\t0.2018\nCTA\tL\t27\t0.2269\nCTC\tL\t22\t0.1849\nCTG\tL\t18\t0.1513\nCTT\tL\t19\t0.1597\nGAA\tE\t20\t0.5405\nGAC\tD\t26\t0.6047\nGAG\tE\t17\t0.4595\nGAT\tD\t17\t0.3953\nGCA\tA\t19\t0.2375\nGCC\tA\t15\t0.1875\nGCG\tA\t28\t0.3500\nGCT\tA\t18\t0.2250\nGGA\tG\t25\t0.3472\nGGC\tG\t20\t0.2778\nGGG\tG\t11\t0.1528\nGGT\tG\t16\t0.2222\nGTA\tV\t17\t0.2429\nGTC\tV\t17\t0.2429\nGTG\tV\t24\t0.3429\nGTT\tV\t12\t0.1714\nTAA\t*\t14\t0.2979\nTAC\tY\t21\t0.5250\nTAG\t*\t17\t0.3617\nTAT\tY\t19\t0.4750\nTCA\tS\t17\t0.1683\nTCC\tS\t22\t0.2178\nTCG\tS\t13\t0.1287\nTCT\tS\t14\t0.1386\nTGA\t*\t16\t0.3404\nTGC\tC\t25\t0.6098\nTGG\tW\t22\t1.0000\nTGT\tC\t16\t0.3902\nTTA\tL\t14\t0.1176\nTTC\tF\t27\t0.5745\nTTG\tL\t19\t0.1597\nTTT\tF\t20\t0.4255\n(rows with a count of 0 are left out here)'
stderr: "on 67\nodd: record 'g10' has an internal stop codon TAG at codon 95\nodd: record 'g11' does not start with a start codon for this table (starts with GTT)\nodd: record 'g11' does not end with a stop codon (ends with CGG)\nodd: record 'g11' has an internal stop codon TAG at codon 18\nodd: record 'g11' has an internal stop codon TGA at codon 41\nodd: record 'g11' has an internal stop codon TAA at codon 55\nodd: record 'g11' has an internal stop codon TAA at codon 61\nodd: record 'odd' length 4 is not a multiple of 3; last 1 base(s) ignored\nodd: record 'odd' does not end with a stop codon (ends with ATG)\n"

## 101. P05, ODD: question 24

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n4\tAAA\tGAA\tK4E\tmissense\n'
stderr: "warning: reference 'r': sequence does not start with ATG (starts with L)\nwarning: sample 's': sequence does not start with ATG (starts with L)\n"

## 102. P05, ODD: question 26

exit 1
stdout: ''
stderr: 'error: sequences have different lengths (reference 18, sample 15); they cannot be compared codon by codon (possible insertion or deletion, or truncation)\nerror: stopping; no comparison written\n'

## 103. P01, DAMAGED: empty read

exit 0
stdout: 'reads_in\t2\nreads_kept\t1\nbases_in\t8\nbases_kept\t8\nmean_quality\t40.00\ngc_percent\t50.00\n'
stderr: 'info: 0 read(s) trimmed, 1 discarded as shorter than 5; kept reads written to /reads.trimmed.fastq\nnote: zero-length reads (1)\n'

## 104. P03, ODD: question 19

exit 0
stdout: 'name\tlength\tgc_percent\tself_complementary\ttm\na\t13\t46.15\tno\tNA\n'
stderr: "note: /primers.tsv line 1: 'a' has degenerate base codes (N); Tm cannot be calculated, reported as NA\n"

## 105. P03, ODD: question 19

exit 1
stdout: ''
stderr: "error: input damaged, stopped: line 1: 'a' has non-ACGT character(s) 'N' (degenerate or invalid bases cannot be given a single melting temperature)\n"

## 106. P10, VALID: ambiguous bases (K, S, M) beside a site

sequences.fasta: '>a\nAAAGAATTCAAA\n>b\nKSMGAATTCMSK\n'
right:  a and b each: 1 site, cut at 4, fragments 8,4.
exit 0
stdout: 'id\tsites\tcuts\tfragments\na\t1\t4\t8,4\nb\t1\t4\t8,4\n'
stderr: 'warning: b: contains ambiguity/unknown bases KMS (6 total); sites overlapping them may be missed or miscounted\n'

## 107. P08, VALID: an ambiguous base (R) in a codon

genes.fasta: '>a\nATGAAATAA\n>b\nATGAARTAA\n'
right:  ATG 2, AAA 1, TAA 2. The AAR codon is left out.
exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t1\t1.0000\nATG\tM\t2\t1.0000\nTAA\t*\t2\t1.0000\n(rows with a count of 0 are left out here)'
stderr: 'odd: 1 codon(s) containing ambiguity codes (e.g. N) were skipped\n'

## 108. P07, VALID: a read with U after the barcode

barcodes.tsv: 'first\tACGT\nsecond\tGGCC\n'
reads.fastq: '@a\nACGTACGT\n+\nIIIIIIII\n@b\nACGTAUGA\n+\nIIIIIIII\n'
right:  first: 2 reads. All other samples 0.
exit 0
stdout: 'sample\treads\tbases\nfirst\t2\t8\nsecond\t0\t0\nambiguous\t0\t0\nunassigned\t0\t0\n'
stderr: 'note: 1 x reads with N or other non-ACGT letters (counted as mismatches)\n'

## 109. P01, VALID: one read has the ambiguous base K (G or T)

reads.fastq: '@a\nACGTACGT\n+\nIIIIIIII\n@b\nACGTKCGT\n+\nIIIIIIII\n'
right:  2 reads and 16 bases in and kept, mean quality 40. GC between 50% and 56.25%, however K is counted.
exit 0
stdout: 'reads_in\t2\nreads_kept\t2\nbases_in\t16\nbases_kept\t16\nmean_quality\t40.00\ngc_percent\t50.00\n'
stderr: 'warning: 1 kept read(s) contain bases other than ACGTN\ncleaned reads written to /reads.trimmed.fastq\n'

## 110. P07, VALID: an ambiguous base (K) after the barcode

barcodes.tsv: 'first\tACGT\nsecond\tGGCC\n'
reads.fastq: '@a\nACGTACGT\n+\nIIIIIIII\n@b\nACGTAKGT\n+\nIIIIIIII\n'
right:  first: 2 reads. All other samples 0.
exit 0
stdout: 'sample\treads\tbases\nfirst\t2\t8\nsecond\t0\t0\nambiguous\t0\t0\nunassigned\t0\t0\n'
stderr: 'note: 1 x reads with N or other non-ACGT letters (counted as mismatches)\n'

## 111. P04, VALID: database proteins that end in * for the stop

query.fasta: '>q\nMKTAYIAK\n'
database.fasta: '>a\nMKTAYIAK\n>b\nMKTAYIAK*\n'
right:  a and b have the same score.
exit 0
stdout: 'rank\tid\tscore\n1\ta\t39\n2\tb\t39\n'
stderr: "warning: database record 'b' ends with a stop symbol '*'; removed\nwarning: database records 'a' and 'b' have identical sequences\n"

## 112. P10, VALID: an ambiguous base (R) far from any site

sequences.fasta: '>a\nAAAGAATTCAAA\n>b\nAARGAATTCAAA\n'
right:  a and b each: 1 site, cut at 4, fragments 8,4.
exit 0
stdout: 'id\tsites\tcuts\tfragments\na\t1\t4\t8,4\nb\t1\t4\t8,4\n'
stderr: 'warning: b: contains ambiguity/unknown bases R (1 total); sites overlapping them may be missed or miscounted\n'

## 113. P06, VALID: a protein with B and Z (Asx and Glx)

proteins.fasta: '>a\nMKTWCC\n>b\nMKTBZC\n'
right:  The row of the clean record is as it would be alone. b may be calculated with averages, given as NA, or left out with a message. A weight for b that ignores B and Z without a word is wrong.
exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\na\t6\t770.98\t0.2333\t0.1667\t5625\nb\t6\t481.63\t-0.0500\t0.0000\t0\n'
stderr: "note: record 'b': ambiguous residue code(s) B, Z ignored in weight, gravy and aromaticity\nnote: record 'b': odd number of cysteines (1); one is unpaired and not counted in extinction\n"
