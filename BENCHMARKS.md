# How fast is it?

Measured with [bench/compare.py](bench/compare.py) on 28 December 2026: Intel Xeon Platinum 8276
at 2.2 GHz (two processors, 56 cores), Blood 0.0.25, Python 3.12.3, biop-ai at commit `bf118378d`
and parasail 1.3.4. Each time is the best of several, and the two sides had to give the same
answers. The raw numbers are in [bench/results.json](bench/results.json).

**Much of biop-ai is C, not Python.** Its aligner is hand-written C, so the alignment tables
compare Blood with C. All tests but the last use one core.

## Everyday work

3 million bases of DNA; 50,000 proteins for FASTA; 1,000 primers of 25 bases for melting
temperature.

| | biop-ai | BioBlood | BioBlood is |
|---|---|---|---|
| CRC64 checksum | 812 ms | 21 ms | 40 times faster |
| GC content | 46 ms | 15 ms | 3.1 times faster |
| Translate | 76 ms | 27 ms | 2.8 times faster |
| Melting temperature | 13 ms | 6 ms | 2.1 times faster |
| Read FASTA | 154 ms | 83 ms | 1.9 times faster |
| Reverse complement | 5.4 ms | 5.6 ms | about the same |

The first versions of reverse complement and translate were 11 and 3 times *slower* than Python.
We found this with the benchmark, and fixed it with two small changes.

The CRC64 is the one test here where biop-ai's inner loop is plain Python.

BioBlood reads the FASTA file into memory before the clock starts, and Python reads it as part of
the job, which helps BioBlood a little.

## Aligning two proteins

Two random proteins of 2,000 letters with BLOSUM62, both called from Python.

| | Gap scores | biop-ai (C) | BioBlood | BioBlood is |
|---|---|---|---|---|
| Global score | open and extend | 13 ms | 15 ms | 1.1 times slower |
| Global score | the same | 8 ms | 15 ms | 1.8 times slower |
| Global alignment | open and extend | 63 ms | 35 ms | 1.8 times faster |
| Global alignment | the same | 31 ms | 35 ms | 1.1 times slower |
| Local score | open and extend | 27 ms | 16 ms | 1.7 times faster |
| Local score | the same | 8 ms | 16 ms | 2.0 times slower |
| Local alignment | open and extend | 92 ms | 72 ms | 1.3 times faster |
| Local alignment | the same | 61 ms | 67 ms | 1.1 times slower |

When opening and extending a gap cost the same, C uses a simpler method that does less work. We
use one method for everything, which keeps the code short.

## Searching a database

Billions of table cells filled each second, on one core. Higher is better. BioBlood and parasail
each searched 20,000 proteins from Swiss-Prot, and biop-ai's aligner, called in a loop, 300 of
them.

| Query | biop-ai | BioBlood | parasail |
|---|---|---|---|
| Haemoglobin alpha, 142 letters | 0.14 | 3.8 | 4.7 |
| p53, 393 letters | 0.14 | 6.1 | 9.5 |
| EGFR, 1,210 letters | 0.14 | 7.8 | 15.5 |

[parasail](https://github.com/jeffdaily/parasail) is a specialist C library. It is
1.2 to 2 times faster than BioBlood. Both fill 16 or more cells at a time with vector instructions, and
biop-ai's aligner fills one.

With more cores, for EGFR:

| Cores | 1 | 2 | 4 | 8 | 16 | 32 | 56 |
|---|---|---|---|---|---|---|---|
| Billion cells a second | 8 | 15 | 28 | 52 | 79 | 95 | 95 |

Up to 8 cores, twice the cores gives nearly twice the speed. After 16 there is little more to
gain on a search this small, because preparing the sequences is done on one core.
