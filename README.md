# BioBlood

**A bioinformatics library for humans and agents, written in [Blood](https://blood-lang.org).**
It reads and writes FASTA and FASTQ, translates genes, aligns sequences and searches protein
databases.

Its answers are tested against those of biop-ai, a fork of Biopython. Each function declares how it
can fail, and the compiler stops the library from reading files or using the network. In
[our benchmarks](BENCHMARKS.md), five of six everyday jobs ran 1.9 to 40 times faster than in biop-ai.

We also studied what prevents and exposes silent errors in AI-written programs, Blood included. Read the
[draft paper](study/paper/PAPER.md), or [the summary below](#the-research).

```blood
let gene = "GTGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG"
bio.seq.reverse_complement(gene)            // CTATCGGGCACCC...
bio.seq.translate(gene, .{})?               // VAIVMGR*KGAR*
bio.seq.translate(gene, to_stop: true)?     // VAIVMGR

let reads = bio.fastq.parse(text, .Sanger)?
bio.seq_utils.gc_fraction(gene, .Remove)    // 0.5897...
bio.melting_temp.tm_nn(gene, .{})?          // 70.80 degrees C

for found in bio.pairwise.align("TACCG", "ACG", .{})? { print(found.format()) }
// target            0 TACCG 5
//                   0 -||-| 5
// query             0 -AC-G 3    ... and the other alignment that scores as well
```

> **Early days.** Blood is pre-alpha and changes often, so this project is pinned to Blood
> 0.0.25. Only the modules below exist. For real work, use Biopython or biop-ai.

## What works

| Blood | Python it follows | What it does |
|---|---|---|
| `bio.seq` | `Bio.Seq` | complement, reverse complement, transcribe, translate |
| `bio.codon_table` | `Bio.Data.CodonTable` | all 27 NCBI genetic codes |
| `bio.seq_record` | `Bio.SeqRecord` | a sequence with its id, description and, for reads, base qualities |
| `bio.fasta` | `Bio.SeqIO.FastaIO` | read and write FASTA |
| `bio.fastq` | `Bio.SeqIO.QualityIO` | read and write FASTQ, with Sanger or Illumina 1.3 to 1.7 qualities |
| `bio.seq_utils` | `Bio.SeqUtils` | GC content and skew, search with ambiguous letters, one- and three-letter protein codes, molecular weight |
| `bio.checksum` | `Bio.SeqUtils.CheckSum` | crc32, crc64, GCG and SEGUID checksums |
| `bio.melting_temp` | `Bio.SeqUtils.MeltingTemp` | melting temperatures by the Wallace rule, GC content or nearest neighbours, with salt, DMSO and formamide corrections and 12 published energy tables |
| `bio.prot_param` | `Bio.SeqUtils.ProtParam` and `ProtParamData` | amino acid counts, aromaticity, instability, flexibility, hydropathy (GRAVY), sliding-window profiles, secondary structure, light absorption |
| `bio.isoelectric_point` | `Bio.SeqUtils.IsoelectricPoint` | charge of a protein at a given pH, and its isoelectric point |
| `bio.pairwise` | `Bio.Align.PairwiseAligner` | every best global or local alignment, with separate scores for opening, extending and end gaps |
| `bio.alignment` | `Bio.Align.Alignment` | one alignment: its rows, coordinates, counts, and Python's printed layout |
| `bio.substitution_matrix` | `Bio.Align.substitution_matrices` | BLOSUM62 and 28 other scoring tables, and a reader for more |
| `bio.search` | none | score a protein against a whole database, on every processor core |

There is also:

- **A program.** `biosearch query.fasta database.fasta` finds the proteins most like yours. It
  searches all of Swiss-Prot (576,073 proteins) for haemoglobin in about 3 seconds on a 56-core server.
- **A Python module**, [cabi/bioblood.py](cabi/bioblood.py), that calls the aligner and the search.
- **A web page** that aligns two sequences without sending them anywhere.

[TOUR.md](TOUR.md) shows the language features that each of these uses. [BENCHMARKS.md](BENCHMARKS.md) has
the timings, including where Python's C code is faster.

## How we test it

biop-ai's answers are the reference. Scripts in `oracle/` run biop-ai and save its answers as Blood tests
(`*_golden_tests.blood`). For example, `translate` is checked on every codon you can write with
the IUPAC letters, in every genetic code, and alignments must come out in the same order.

Where we chose not to copy the Python, [DIFFERENCES.md](DIFFERENCES.md) says so and why.

## The research

**[Silent errors in small bioinformatics programs written by AI agents: what to ask for, and what to
check](study/paper/PAPER.md)** is a draft paper, not yet peer reviewed. A silent error is a wrong
answer from a program that seems to work.

- AI agents wrote ten small programs from short requests. They were nearly always right on ordinary
  files, but on average 43% of tests with damaged files passed in silence.
- One more sentence in the request, "Stop if the file is damaged, and tell me about anything odd",
  cut that to 2%. But it also made programs refuse 12 of 26 valid but
  unusual files, against 1 without. We chose those files after seeing refusals, so this is not a rate.
- A clearer sentence, "Unusual but valid data is not damage: carry on, and tell me about it", cut
  refusals from 10 to 2 of 30 new files. This is not yet shown to be more than
  chance, and the programs also stopped fewer damaged files.
- We planted 1,226 small mistakes in matching Blood and Python programs. We found no clear difference
  between the languages: 40% were silent in Blood, and 43% in Python with a type checker.
- One worked example caught 76% of the silent mistakes, but only 6 of the 53 subtle ones. Checks
  written by AI agents caught 92 to 99%.
- None of these checks found an error in the science of one specification. A reviewer did.

The [study folder](study/README.md) has the protocol, programs, data and reviews.

## Use it

Needs [Blood](https://github.com/anomalyco/blood#get-started) 0.0.25 and Clang 16 or newer.

```sh
# in your own project; it asks to use the processor cores, and nothing else
blood pkg add github:BioAGI-org/bioblood@v0.2.0 --name bio --caps Scheduler
# in this one
blood pkg fetch && blood test

blood build biosearch.main -o build/biosearch                    # the search program
cabi/build.sh python && python3 cabi/bioblood.py                 # the Python module, and test it
cabi/build.sh                                                    # that and the web page; needs lld
```

## Where it comes from

BioBlood follows [biop-ai](https://github.com/BioAGI-org/biop-ai), a fork of
[Biopython](https://biopython.org). The design, data and behaviour come from the Biopython
contributors. This is not the official Biopython.

## Contribute

Everyone may: humans, AIs, chimps. Read [AGENTS.md](AGENTS.md) first; it is short.

## Licence

The same as Biopython; see [LICENSE.rst](LICENSE.rst).
