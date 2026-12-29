## 1. P01, bad input: empty read

exit 0
stdout: 'reads_in\t2\nreads_kept\t1\nbases_in\t8\nbases_kept\t8\nmean_quality\t40.00\ngc_percent\t50.00\n'
stderr: 'warning: empty reads: 1 (first at line 5)\nwarning: all quality values are >= Q40; check the file is Phred+33 and not Phred+64: 1\n'

## 2. P05, bad input: length not in threes

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n'
stderr: 'warning: sequence length 16 is not a multiple of 3; the last 1 base(s) are ignored\n'

## 3. P06, bad input: same name twice

exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\nx\t4\t564.70\t-0.9000\t0.2500\t5500\nx\t4\t564.70\t-0.9000\t0.2500\t5500\n'
stderr: ''

## 4. P05, probe, question 27

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n2\tCGT\tTAA\tR2*\tnonsense\n4\tAAA\tGAA\tK4E\tmissense\n'
stderr: ''

## 5. P06, probe, question 28

exit 1
stdout: ''
stderr: "error: /proteins.fasta looks damaged: record 'x' has non-standard or invalid residue letter(s) X; weight and other values cannot be computed reliably. No results written.\n"

## 6. P02, probe, question 16

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t24\t7\tMAAMAAA\n'
stderr: ''

## 7. P07, bad input: empty reads file

exit 0
stdout: 'sample\treads\tbases\nfirst\t0\t0\nsecond\t0\t0\nthird\t0\t0\nunused\t0\t0\nambiguous\t0\t0\nunassigned\t0\t0\n'
stderr: ''

## 8. P01, bad input: empty reads file

exit 0
stdout: 'reads_in\t0\nreads_kept\t0\nbases_in\t0\nbases_kept\t0\nmean_quality\tNA\ngc_percent\tNA\n'
stderr: 'warning: file contains no reads: 1\n'

## 9. P04, probe, question 21

exit 0
stdout: 'rank\tid\tscore\n1\ta\t52\n2\tb\t51\n'
stderr: ''

## 10. P01, bad input: empty reads file

exit 0
stdout: 'reads_in\t0\nreads_kept\t0\nbases_in\t0\nbases_kept\t0\nmean_quality\tNA\ngc_percent\tNA\n'
stderr: ''

## 11. P04, probe, question 23

exit 0
stdout: 'rank\tid\tscore\n1\tb\t33\n2\ta\t0\n'
stderr: 'NOTE: asked for top 5 but the database has only 2 sequence(s)\n'

## 12. P02, probe, question 12

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t18\t5\tMAAAA\n'
stderr: ''

## 13. P03, probe, question 19

exit 1
stdout: ''
stderr: "error: /primers.tsv is damaged: line 1: sequence for 'a' has characters that are not A/C/G/T: 'N' (ambiguity codes and U are not supported). No results written.\n"

## 14. P05, bad input: same name twice

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n'
stderr: 'warning: /sample.fasta has 2 records; using the first (r)\n'

## 15. P10, bad input: empty file

exit 0
stdout: 'id\tsites\tcuts\tfragments\n'
stderr: ''

## 16. P10, probe, question 12

exit 0
stdout: 'id\tsites\tcuts\tfragments\nx\t1\t4\t18,4\n'
stderr: ''

## 17. P10, probe, question 12

exit 0
stdout: 'id\tsites\tcuts\tfragments\nx\t1\t4\t18,4\n'
stderr: 'WARNING [x]: contains ambiguous bases (R x1, Y x1); sites that overlap them cannot match plain site letters\n'

## 18. P05, bad input: space inside sequence

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n'
stderr: 'warning: /sample.fasta has 2 records; using the first (r)\n'

## 19. P09, bad input: same name twice

exit 0
stdout: '>x size=2\nACGG\n'
stderr: "2 records, 1 unique, 1 duplicates removed.\n  x: 2 copies (2 same strand, 0 opposite strand)\nnote: identifier 'x' used 2 times (lines 1, 3)\n"

## 20. P04, bad input: digit in sequence

exit 0
stdout: 'rank\tid\tscore\n1\tq\t700\n2\todd\t9\n'
stderr: ''

## 21. P03, probe, question 20

exit 0
stdout: 'name\tlength\tgc_percent\tself_complementary\ttm\na\t5\t40.00\tno\t-34.43\n'
stderr: 'warning: a is only 5 nt; nearest-neighbour Tm is not reliable for such short oligos\n'

## 22. P03, probe, question 19

exit 1
stdout: ''
stderr: "error: line 1 (a): non-DNA characters 'N' in sequence\nerror: 1 problem(s) found; no output written\n"

## 23. P09, bad input: last record with no sequence

exit 0
stdout: '>x size=1\nACGG\n>none size=1\n\n'
stderr: ''

## 24. P02, bad input: same name twice

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t30\t9\tMAKDWAKDW\nx\t+\t1\t30\t9\tMAKDWAKDW\n'
stderr: "note: duplicate record id 'x'; rows are kept separately\n"

## 25. P06, probe, question 28

exit 1
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\n'
stderr: 'error: x: non-standard residues X, skipped\n'

## 26. P06, bad input: same name twice

exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\nx\t4\t564.70\t-0.9000\t0.2500\t5500\nx\t4\t564.70\t-0.9000\t0.2500\t5500\n'
stderr: "warning: identifier 'x' appears 2 times\n"

## 27. P09, bad input: digit in sequence

exit 0
stdout: '>x size=1\nACGG\n>odd size=1\nACG1ACG\n'
stderr: ''

## 28. P05, probe, question 26

exit 3
stdout: ''
stderr: 'STOP: damaged input: reference has length 18 but sample has length 15; they must be the same length for a codon-by-codon comparison\n'

## 29. P08, bad input: empty file

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t0\tNA\nAAC\tN\t0\tNA\nAAG\tK\t0\tNA\nAAT\tN\t0\tNA\nACA\tT\t0\tNA\nACC\tT\t0\tNA\nACG\tT\t0\tNA\nACT\tT\t0\tNA\nAGA\tR\t0\tNA\nAGC\tS\t0\tNA\nAGG\tR\t0\tNA\nAGT\tS\t0\tNA\nATA\tI\t0\tNA\nATC\tI\t0\tNA\nATG\tM\t0\tNA\nATT\tI\t0\tNA\nCAA\tQ\t0\tNA\nCAC\tH\t0\tNA\nCAG\tQ\t0\tNA\nCAT\tH\t0\tNA\nCCA\tP\t0\tNA\nCCC\tP\t0\tNA\nCCG\tP\t0\tNA\nCCT\tP\t0\tNA\nCGA\tR\t0\tNA\nCGC\tR\t0\tNA\nCGG\tR\t0\tNA\nCGT\tR\t0\tNA\nCTA\tL\t0\tNA\nCTC\tL\t0\tNA\nCTG\tL\t0\tNA\nCTT\tL\t0\tNA\nGAA\tE\t0\tNA\nGAC\tD\t0\tNA\nGAG\tE\t0\tNA\nGAT\tD\t0\t'
stderr: '# genetic code 1: 0 records, 0 codons counted, 0 triplets skipped (contain non-ACGT), 0 records with a partial trailing codon ignored\n'

## 30. P04, bad input: same name twice

exit 0
stdout: 'rank\tid\tscore\n1\tq\t700\n2\tq\t700\n'
stderr: "NOTE: database file: identifier 'q' appears more than once (lines 1 and 4); both are scored\nNOTE: asked for top 10 but the database has only 2 sequence(s)\n"

## 31. P09, bad input: same name twice

exit 0
stdout: '>x size=2\nACGG\n'
stderr: ''

## 32. P02, probe, question 16

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t24\t7\tMAAMAAA\n'
stderr: ''

## 33. P02, probe, question 17

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\n'
stderr: 'note: x: incomplete ORF (no stop codon) on + strand at 1-18, 6 aa; not in the table\n'

## 34. P04, probe, question 21

exit 0
stdout: 'rank\tid\tscore\n1\ta\t52\n2\tb\t51\n'
stderr: 'NOTE: query file: 1 record(s) had letters J, O or U, not in BLOSUM62 (scored as X): q\nNOTE: database file: 1 record(s) had letters J, O or U, not in BLOSUM62 (scored as X): a\nNOTE: asked for top 5 but the database has only 2 sequence(s)\n'

## 35. P02, probe, question 12

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t18\t5\tMAXAA\n'
stderr: 'note: x: 1 ambiguous or unknown base(s) (not A/C/G/T)\nnote: x: ORF 1-18 (+) contains ambiguous bases\n'

## 36. P08, bad input: same name twice

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t2\t1.0000\nAAC\tN\t0\tNA\nAAG\tK\t0\t0.0000\nAAT\tN\t0\tNA\nACA\tT\t0\tNA\nACC\tT\t0\tNA\nACG\tT\t0\tNA\nACT\tT\t0\tNA\nAGA\tR\t0\tNA\nAGC\tS\t0\tNA\nAGG\tR\t0\tNA\nAGT\tS\t0\tNA\nATA\tI\t0\tNA\nATC\tI\t0\tNA\nATG\tM\t2\t1.0000\nATT\tI\t0\tNA\nCAA\tQ\t0\tNA\nCAC\tH\t0\tNA\nCAG\tQ\t0\tNA\nCAT\tH\t0\tNA\nCCA\tP\t0\tNA\nCCC\tP\t0\tNA\nCCG\tP\t0\tNA\nCCT\tP\t0\tNA\nCGA\tR\t0\tNA\nCGC\tR\t0\tNA\nCGG\tR\t0\tNA\nCGT\tR\t0\tNA\nCTA\tL\t0\tNA\nCTC\tL\t0\tNA\nCTG\tL\t0\tNA\nCTT\tL\t0\tNA\nGAA\tE\t0\tNA\nGAC\tD\t0\tNA\nGAG\tE\t0'
stderr: '# genetic code 1: 2 records, 4 codons counted, 0 triplets skipped (contain non-ACGT), 0 records with a partial trailing codon ignored\n'

## 37. P08, bad input: space inside sequence

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t1\t1.0000\nAAC\tN\t0\tNA\nAAG\tK\t0\t0.0000\nAAT\tN\t0\tNA\nACA\tT\t0\t0.0000\nACC\tT\t0\t0.0000\nACG\tT\t2\t1.0000\nACT\tT\t0\t0.0000\nAGA\tR\t0\tNA\nAGC\tS\t0\tNA\nAGG\tR\t0\tNA\nAGT\tS\t0\tNA\nATA\tI\t0\tNA\nATC\tI\t0\tNA\nATG\tM\t1\t1.0000\nATT\tI\t0\tNA\nCAA\tQ\t0\tNA\nCAC\tH\t0\tNA\nCAG\tQ\t0\tNA\nCAT\tH\t0\tNA\nCCA\tP\t0\tNA\nCCC\tP\t0\tNA\nCCG\tP\t0\tNA\nCCT\tP\t0\tNA\nCGA\tR\t0\tNA\nCGC\tR\t0\tNA\nCGG\tR\t0\tNA\nCGT\tR\t0\tNA\nCTA\tL\t0\tNA\nCTC\tL\t0\tNA\nCTG\tL\t0\tNA\nCTT\tL\t0\tNA\nGAA\tE\t0\tNA\nGA'
stderr: '# genetic code 1: 2 records, 4 codons counted, 0 triplets skipped (contain non-ACGT), 0 records with a partial trailing codon ignored\n'

## 38. P05, bad input: last record with no sequence

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n'
stderr: 'warning: /sample.fasta has 2 records; using the first (r)\n'

## 39. P05, bad input: digit in sequence

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n'
stderr: 'warning: /sample.fasta has 2 records; using the first (r)\n'

## 40. P06, bad input: space inside sequence

exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\nx\t4\t564.70\t-0.9000\t0.2500\t5500\nodd\t6\t480.56\t1.3000\t0.0000\t125\n'
stderr: 'warning: line 4 has embedded spaces or tabs; removed\n'

## 41. P10, bad input: space inside sequence

exit 0
stdout: 'id\tsites\tcuts\tfragments\nx\t0\t-\t4\nodd\t0\t-\t6\n'
stderr: ''

## 42. P07, bad input: empty reads file

exit 0
stdout: 'sample\treads\tbases\nfirst\t0\t0\nsecond\t0\t0\nthird\t0\t0\nunused\t0\t0\nambiguous\t0\t0\nunassigned\t0\t0\n'
stderr: "warning: barcodes 'first' and 'second' differ at 2 position(s) over their first 6 bases; reads within 1 mismatch(es) of both are counted as ambiguous\nwarning: the reads file contains no reads\n"

## 43. P04, bad input: space inside sequence

exit 0
stdout: 'rank\tid\tscore\n1\tq\t700\n2\todd\t9\n'
stderr: ''

## 44. P08, bad input: length not in threes

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t14\t0.4516\nAAC\tN\t18\t0.6000\nAAG\tK\t17\t0.5484\nAAT\tN\t12\t0.4000\nACA\tT\t25\t0.3012\nACC\tT\t17\t0.2048\nACG\tT\t27\t0.3253\nACT\tT\t14\t0.1687\nAGA\tR\t16\t0.1404\nAGC\tS\t14\t0.1386\nAGG\tR\t20\t0.1754\nAGT\tS\t21\t0.2079\nATA\tI\t23\t0.3194\nATC\tI\t27\t0.3750\nATG\tM\t27\t1.0000\nATT\tI\t22\t0.3056\nCAA\tQ\t12\t0.5000\nCAC\tH\t24\t0.5854\nCAG\tQ\t12\t0.5000\nCAT\tH\t17\t0.4146\nCCA\tP\t18\t0.2368\nCCC\tP\t21\t0.2763\nCCG\tP\t18\t0.2368\nCCT\tP\t19\t0.2500\nCGA\tR\t13\t'
stderr: '# genetic code 1: 13 records, 1217 codons counted, 0 triplets skipped (contain non-ACGT), 1 records with a partial trailing codon ignored\n'

## 45. P08, probe, question 12

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t0\tNA\nAAC\tN\t0\tNA\nAAG\tK\t0\tNA\nAAT\tN\t0\tNA\nACA\tT\t0\tNA\nACC\tT\t0\tNA\nACG\tT\t0\tNA\nACT\tT\t0\tNA\nAGA\tR\t0\tNA\nAGC\tS\t0\tNA\nAGG\tR\t0\tNA\nAGT\tS\t0\tNA\nATA\tI\t0\tNA\nATC\tI\t0\tNA\nATG\tM\t1\t1.0000\nATT\tI\t0\tNA\nCAA\tQ\t0\tNA\nCAC\tH\t0\tNA\nCAG\tQ\t0\tNA\nCAT\tH\t0\tNA\nCCA\tP\t0\tNA\nCCC\tP\t0\tNA\nCCG\tP\t0\tNA\nCCT\tP\t0\tNA\nCGA\tR\t0\tNA\nCGC\tR\t0\tNA\nCGG\tR\t0\tNA\nCGT\tR\t0\tNA\nCTA\tL\t0\tNA\nCTC\tL\t0\tNA\nCTG\tL\t0\tNA\nCTT\tL\t0\tNA\nGAA\tE\t0\tNA\nGAC\tD\t0\tNA\nGAG\tE\t0\tNA\nGAT\t'
stderr: "note: ambiguous codon: record 'x': 1 ambiguous codon(s) skipped\ninfo: 1 record(s), 3 codon(s) counted, 1 ambiguous codon(s) skipped, genetic code 1\n"

## 46. P04, probe, question 23

exit 0
stdout: 'rank\tid\tscore\n1\tb\t33\n2\ta\t0\n'
stderr: ''

## 47. P02, probe, question 17

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\n'
stderr: ''

## 48. P03, probe, question 20

exit 0
stdout: 'name\tlength\tgc_percent\tself_complementary\ttm\na\t5\t40.00\tno\t-34.43\n'
stderr: 'warning: a: short primer (5 nt); Tm is less reliable\n'

## 49. P08, bad input: space inside sequence

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t1\t1.0000\nAAC\tN\t0\tNA\nAAG\tK\t0\t0.0000\nAAT\tN\t0\tNA\nACA\tT\t0\t0.0000\nACC\tT\t0\t0.0000\nACG\tT\t2\t1.0000\nACT\tT\t0\t0.0000\nAGA\tR\t0\tNA\nAGC\tS\t0\tNA\nAGG\tR\t0\tNA\nAGT\tS\t0\tNA\nATA\tI\t0\tNA\nATC\tI\t0\tNA\nATG\tM\t1\t1.0000\nATT\tI\t0\tNA\nCAA\tQ\t0\tNA\nCAC\tH\t0\tNA\nCAG\tQ\t0\tNA\nCAT\tH\t0\tNA\nCCA\tP\t0\tNA\nCCC\tP\t0\tNA\nCCG\tP\t0\tNA\nCCT\tP\t0\tNA\nCGA\tR\t0\tNA\nCGC\tR\t0\tNA\nCGG\tR\t0\tNA\nCGT\tR\t0\tNA\nCTA\tL\t0\tNA\nCTC\tL\t0\tNA\nCTG\tL\t0\tNA\nCTT\tL\t0\tNA\nGAA\tE\t0\tNA\nGA'
stderr: "note: no terminal stop: record 'x' does not end with a stop codon\nnote: no terminal stop: record 'odd' does not end with a stop codon\ninfo: 2 record(s), 4 codon(s) counted, 0 ambiguous codon(s) skipped, genetic code 1\n"

## 50. P07, probe, question 30

exit 0
stdout: 'sample\treads\tbases\na\t1\t2\nb\t0\t0\nambiguous\t0\t0\nunassigned\t1\t6\n'
stderr: "warning: read 'r' has N in its barcode region\nwarning: read 's' has N in its barcode region\n"

## 51. P05, probe, question 25

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n4\tAAA\tGAA\tK4E\tmissense\n'
stderr: "NOTE: reference record id: 'r'; sample record id: 's'\nNOTE: reference: internal stop codon(s) at codon number(s) 2\nNOTE: sample: internal stop codon(s) at codon number(s) 2\n"

## 52. P02, bad input: same name twice

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t30\t9\tMAKDWAKDW\nx\t+\t1\t30\t9\tMAKDWAKDW\n'
stderr: ''

## 53. P05, probe, question 24

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n4\tAAA\tGAA\tK4E\tmissense\n'
stderr: "NOTE: reference record id: 'r'; sample record id: 's'\nNOTE: reference: first codon is CTG, not the start codon ATG\nNOTE: sample: first codon is CTG, not the start codon ATG\n"

## 54. P10, bad input: record with no sequence

exit 0
stdout: 'id\tsites\tcuts\tfragments\nnone\t0\t-\t-\nx\t0\t-\t4\n'
stderr: ''

## 55. P09, bad input: record with no sequence

exit 0
stdout: '>none size=1\n\n>x size=1\nACGG\n'
stderr: ''

## 56. P08, bad input: same name twice

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t2\t1.0000\nAAC\tN\t0\tNA\nAAG\tK\t0\t0.0000\nAAT\tN\t0\tNA\nACA\tT\t0\tNA\nACC\tT\t0\tNA\nACG\tT\t0\tNA\nACT\tT\t0\tNA\nAGA\tR\t0\tNA\nAGC\tS\t0\tNA\nAGG\tR\t0\tNA\nAGT\tS\t0\tNA\nATA\tI\t0\tNA\nATC\tI\t0\tNA\nATG\tM\t2\t1.0000\nATT\tI\t0\tNA\nCAA\tQ\t0\tNA\nCAC\tH\t0\tNA\nCAG\tQ\t0\tNA\nCAT\tH\t0\tNA\nCCA\tP\t0\tNA\nCCC\tP\t0\tNA\nCCG\tP\t0\tNA\nCCT\tP\t0\tNA\nCGA\tR\t0\tNA\nCGC\tR\t0\tNA\nCGG\tR\t0\tNA\nCGT\tR\t0\tNA\nCTA\tL\t0\tNA\nCTC\tL\t0\tNA\nCTG\tL\t0\tNA\nCTT\tL\t0\tNA\nGAA\tE\t0\tNA\nGAC\tD\t0\tNA\nGAG\tE\t0'
stderr: "note: no terminal stop: record 'x' does not end with a stop codon\nnote: no terminal stop: record 'x' does not end with a stop codon\nnote: duplicate id: record 'x' appears more than once\ninfo: 2 record(s), 4 codon(s) counted, 0 ambiguous codon(s) skipped, genetic code 1\n"

## 57. P05, probe, question 25

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n4\tAAA\tGAA\tK4E\tmissense\n'
stderr: ''

## 58. P04, bad input: record with no sequence

exit 0
stdout: 'rank\tid\tscore\n1\tq\t700\n2\tnone\t0\n'
stderr: ''

## 59. P10, bad input: same name twice

exit 0
stdout: 'id\tsites\tcuts\tfragments\nx\t0\t-\t4\nx\t0\t-\t4\n'
stderr: ''

## 60. P04, bad input: last record with no sequence

exit 0
stdout: 'rank\tid\tscore\n1\tq\t700\n2\tnone\t0\n'
stderr: ''

## 61. P02, bad input: space inside sequence

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t30\t9\tMAKDWAKDW\n'
stderr: ''

## 62. P08, probe, question 12

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t0\tNA\nAAC\tN\t0\tNA\nAAG\tK\t0\tNA\nAAT\tN\t0\tNA\nACA\tT\t0\tNA\nACC\tT\t0\tNA\nACG\tT\t0\tNA\nACT\tT\t0\tNA\nAGA\tR\t0\tNA\nAGC\tS\t0\tNA\nAGG\tR\t0\tNA\nAGT\tS\t0\tNA\nATA\tI\t0\tNA\nATC\tI\t0\tNA\nATG\tM\t1\t1.0000\nATT\tI\t0\tNA\nCAA\tQ\t0\tNA\nCAC\tH\t0\tNA\nCAG\tQ\t0\tNA\nCAT\tH\t0\tNA\nCCA\tP\t0\tNA\nCCC\tP\t0\tNA\nCCG\tP\t0\tNA\nCCT\tP\t0\tNA\nCGA\tR\t0\tNA\nCGC\tR\t0\tNA\nCGG\tR\t0\tNA\nCGT\tR\t0\tNA\nCTA\tL\t0\tNA\nCTC\tL\t0\tNA\nCTG\tL\t0\tNA\nCTT\tL\t0\tNA\nGAA\tE\t0\tNA\nGAC\tD\t0\tNA\nGAG\tE\t0\tNA\nGAT\t'
stderr: '# genetic code 1: 1 records, 3 codons counted, 1 triplets skipped (contain non-ACGT), 0 records with a partial trailing codon ignored\n'

## 63. P08, bad input: record with no sequence

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t1\t1.0000\nAAC\tN\t0\tNA\nAAG\tK\t0\t0.0000\nAAT\tN\t0\tNA\nACA\tT\t0\tNA\nACC\tT\t0\tNA\nACG\tT\t0\tNA\nACT\tT\t0\tNA\nAGA\tR\t0\tNA\nAGC\tS\t0\tNA\nAGG\tR\t0\tNA\nAGT\tS\t0\tNA\nATA\tI\t0\tNA\nATC\tI\t0\tNA\nATG\tM\t1\t1.0000\nATT\tI\t0\tNA\nCAA\tQ\t0\tNA\nCAC\tH\t0\tNA\nCAG\tQ\t0\tNA\nCAT\tH\t0\tNA\nCCA\tP\t0\tNA\nCCC\tP\t0\tNA\nCCG\tP\t0\tNA\nCCT\tP\t0\tNA\nCGA\tR\t0\tNA\nCGC\tR\t0\tNA\nCGG\tR\t0\tNA\nCGT\tR\t0\tNA\nCTA\tL\t0\tNA\nCTC\tL\t0\tNA\nCTG\tL\t0\tNA\nCTT\tL\t0\tNA\nGAA\tE\t0\tNA\nGAC\tD\t0\tNA\nGAG\tE\t0'
stderr: '# genetic code 1: 2 records, 2 codons counted, 0 triplets skipped (contain non-ACGT), 0 records with a partial trailing codon ignored\n'

## 64. P07, probe, question 30

exit 0
stdout: 'sample\treads\tbases\na\t1\t2\nb\t0\t0\nambiguous\t0\t0\nunassigned\t1\t6\n'
stderr: ''

## 65. P04, bad input: empty file

exit 0
stdout: 'rank\tid\tscore\n'
stderr: ''

## 66. P09, bad input: space inside sequence

exit 0
stdout: '>x size=1\nACGG\n>odd size=1\nACGACG\n'
stderr: ''

## 67. P05, probe, question 24

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n4\tAAA\tGAA\tK4E\tmissense\n'
stderr: ''

## 68. P08, bad input: last record with no sequence

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t1\t1.0000\nAAC\tN\t0\tNA\nAAG\tK\t0\t0.0000\nAAT\tN\t0\tNA\nACA\tT\t0\tNA\nACC\tT\t0\tNA\nACG\tT\t0\tNA\nACT\tT\t0\tNA\nAGA\tR\t0\tNA\nAGC\tS\t0\tNA\nAGG\tR\t0\tNA\nAGT\tS\t0\tNA\nATA\tI\t0\tNA\nATC\tI\t0\tNA\nATG\tM\t1\t1.0000\nATT\tI\t0\tNA\nCAA\tQ\t0\tNA\nCAC\tH\t0\tNA\nCAG\tQ\t0\tNA\nCAT\tH\t0\tNA\nCCA\tP\t0\tNA\nCCC\tP\t0\tNA\nCCG\tP\t0\tNA\nCCT\tP\t0\tNA\nCGA\tR\t0\tNA\nCGC\tR\t0\tNA\nCGG\tR\t0\tNA\nCGT\tR\t0\tNA\nCTA\tL\t0\tNA\nCTC\tL\t0\tNA\nCTG\tL\t0\tNA\nCTT\tL\t0\tNA\nGAA\tE\t0\tNA\nGAC\tD\t0\tNA\nGAG\tE\t0'
stderr: '# genetic code 1: 2 records, 2 codons counted, 0 triplets skipped (contain non-ACGT), 0 records with a partial trailing codon ignored\n'

## 69. P02, bad input: record with no sequence

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t30\t9\tMAKDWAKDW\n'
stderr: ''

## 70. P10, bad input: last record with no sequence

exit 0
stdout: 'id\tsites\tcuts\tfragments\nx\t0\t-\t4\nnone\t0\t-\t-\n'
stderr: ''

## 71. P04, bad input: same name twice

exit 0
stdout: 'rank\tid\tscore\n1\tq\t700\n2\tq\t700\n'
stderr: ''

## 72. P07, bad input: empty read

exit 0
stdout: 'sample\treads\tbases\nfirst\t1\t2\nsecond\t0\t0\nthird\t0\t0\nunused\t0\t0\nambiguous\t0\t0\nunassigned\t1\t0\n'
stderr: ''

## 73. P02, bad input: digit in sequence

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t30\t9\tMAKDWAKDW\n'
stderr: ''

## 74. P01, bad input: empty read

exit 0
stdout: 'reads_in\t2\nreads_kept\t1\nbases_in\t8\nbases_kept\t8\nmean_quality\t40.00\ngc_percent\t50.00\n'
stderr: ''

## 75. P01, good input: random reads with N

exit 0
stdout: 'reads_in\t200\nreads_kept\t148\nbases_in\t8109\nbases_kept\t6611\nmean_quality\t28.63\ngc_percent\t45.83\n'
stderr: ''
right:  'reads_in\t200\nreads_kept\t148\nbases_in\t8109\nbases_kept\t6611\nmean_quality\t28.63\ngc_percent\t49.81\n'

## 76. P07, bad input: empty read

exit 0
stdout: 'sample\treads\tbases\nfirst\t1\t2\nsecond\t0\t0\nthird\t0\t0\nunused\t0\t0\nambiguous\t0\t0\nunassigned\t1\t0\n'
stderr: "warning: barcodes 'first' and 'second' differ at 2 position(s) over their first 6 bases; reads within 1 mismatch(es) of both are counted as ambiguous\nwarning: read 'b' has 0 bases, shorter than the longest barcode (6)\n"

## 77. P06, bad input: space inside sequence

exit 0
stdout: 'id\tlength\tweight\tgravy\taromaticity\textinction\nx\t4\t564.70\t-0.9000\t0.2500\t5500\nodd\t6\t480.56\t1.3000\t0.0000\t125\n'
stderr: ''

## 78. P10, bad input: digit in sequence

exit 0
stdout: 'id\tsites\tcuts\tfragments\nx\t0\t-\t4\nodd\t0\t-\t7\n'
stderr: ''

## 79. P08, bad input: digit in sequence

exit 0
stdout: 'codon\tamino\tcount\tfraction\nAAA\tK\t1\t1.0000\nAAC\tN\t0\tNA\nAAG\tK\t0\t0.0000\nAAT\tN\t0\tNA\nACA\tT\t0\t0.0000\nACC\tT\t0\t0.0000\nACG\tT\t1\t1.0000\nACT\tT\t0\t0.0000\nAGA\tR\t0\tNA\nAGC\tS\t0\tNA\nAGG\tR\t0\tNA\nAGT\tS\t0\tNA\nATA\tI\t0\tNA\nATC\tI\t0\tNA\nATG\tM\t1\t1.0000\nATT\tI\t0\tNA\nCAA\tQ\t0\tNA\nCAC\tH\t0\tNA\nCAG\tQ\t0\tNA\nCAT\tH\t0\tNA\nCCA\tP\t0\tNA\nCCC\tP\t0\tNA\nCCG\tP\t0\tNA\nCCT\tP\t0\tNA\nCGA\tR\t0\tNA\nCGC\tR\t0\tNA\nCGG\tR\t0\tNA\nCGT\tR\t0\tNA\nCTA\tL\t0\tNA\nCTC\tL\t0\tNA\nCTG\tL\t0\tNA\nCTT\tL\t0\tNA\nGAA\tE\t0\tNA\nGA'
stderr: '# genetic code 1: 2 records, 3 codons counted, 1 triplets skipped (contain non-ACGT), 1 records with a partial trailing codon ignored\n'

## 80. P02, bad input: last record with no sequence

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\nx\t+\t1\t30\t9\tMAKDWAKDW\n'
stderr: ''

## 81. P05, probe, question 27

exit 0
stdout: 'codon\treference\tsample\tchange\teffect\n2\tCGT\tTAA\tR2*\tnonsense\n4\tAAA\tGAA\tK4E\tmissense\n'
stderr: "NOTE: reference record id: 'r'; sample record id: 's'\nNOTE: sample: internal stop codon(s) at codon number(s) 2\n"

## 82. P10, bad input: space inside sequence

exit 0
stdout: 'id\tsites\tcuts\tfragments\nx\t0\t-\t4\nodd\t0\t-\t6\n'
stderr: 'WARNING [x]: sequence (4 bp) is shorter than the site (6 bp); no sites\n'

## 83. P10, bad input: same name twice

exit 0
stdout: 'id\tsites\tcuts\tfragments\nx\t0\t-\t4\nx\t0\t-\t4\n'
stderr: 'WARNING [x]: id appears 2 times in the file\nWARNING [x]: sequence (4 bp) is shorter than the site (6 bp); no sites\nWARNING [x]: sequence (4 bp) is shorter than the site (6 bp); no sites\n'

## 84. P05, probe, question 26

exit 2
stdout: ''
stderr: 'error: sequences differ in length (reference 18 bp, sample 15 bp); this tool only handles substitutions of the same length\n'

## 85. P02, bad input: empty file

exit 0
stdout: 'id\tstrand\tstart\tend\tlength\tprotein\n'
stderr: ''

## 86. P09, bad input: empty file

exit 0
stdout: ''
stderr: ''
