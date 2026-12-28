# By our Blood

[biop-ai](https://github.com/BioAGI-org/biop-ai), written again in
[Blood](https://blood-lang.org). biop-ai is itself a fork of
[Biopython](https://biopython.org). This is not the official Biopython.

```blood
let gene = "GTGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG"
bio.seq.reverse_complement(gene)            // CTATCGGGCACCC...
bio.seq.translate(gene, .{})?               // VAIVMGR*KGAR*
bio.seq.translate(gene, to_stop: true)?     // VAIVMGR

let reads = bio.fastq.parse(text, .Sanger)?
bio.seq_utils.gc_fraction(gene, .Remove)    // 0.5897...
bio.melting_temp.tm_nn(gene, .{})?          // 70.80 degrees C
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

## How we know it is right

The Python is the judge. Scripts in `oracle/` run biop-ai and save its answers as Blood tests
(`*_golden_tests.blood`). For example, `translate` is checked on every codon you can write with
the IUPAC letters, in every genetic code.

Where we chose not to copy the Python, [DIFFERENCES.md](DIFFERENCES.md) says so and why.

## Use it

Needs [Blood](https://github.com/anomalyco/blood#get-started) 0.0.25 and Clang 16 or newer.

```sh
blood pkg add github:BioAGI-org/by-our-blood@v0.1.0 --name bio   # in your own project
blood test                                                       # in this one
```

## Contribute

Everyone may: humans, AIs, chimps. Read [AGENTS.md](AGENTS.md) first; it is short.

## Licence

The same as Biopython; see [LICENSE.rst](LICENSE.rst). The design, data and behaviour come from
the Biopython contributors.
