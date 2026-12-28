# By our Blood

[biop-ai](https://github.com/BioAGI-org/biop-ai), written again in
[Blood](https://blood-lang.org). biop-ai is itself a fork of
[Biopython](https://biopython.org). This is not the official Biopython.

```blood
let gene = "GTGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG"
bio.seq.reverse_complement(gene)            // CTATCGGGCACCC...
bio.seq.translate(gene, .{})?               // VAIVMGR*KGAR*
bio.seq.translate(gene, to_stop: true)?     // VAIVMGR
```

> **Early days.** Blood is pre-alpha and changes often, so this project is pinned to Blood
> 0.0.25. Only the modules below exist. For real work, use Biopython or biop-ai.

## What works

| Blood | Python it follows | What it does |
|---|---|---|
| `bio.seq` | `Bio.Seq` | complement, reverse complement, transcribe, translate |
| `bio.codon_table` | `Bio.Data.CodonTable` | all 27 NCBI genetic codes |

## How we know it is right

The Python is the judge. Scripts in `oracle/` run biop-ai and save its answers as Blood tests
(`*_golden_tests.blood`). For example, `translate` is checked on every codon you can write with
the IUPAC letters, in every genetic code.

### Differences

Places where we chose not to copy the Python:

- `X` in a nucleotide sequence means exactly what `N` means. In Python, `TAN` translates to `X`
  but `TAX` is an error.
- Python warns about one or two bases left over at the end of a sequence. We ignore them quietly.

## Use it

Needs [Blood](https://github.com/anomalyco/blood#get-started) 0.0.25 and Clang 16 or newer.

```sh
blood pkg add github:BioAGI-org/by-our-blood@main   # in your own project
blood test                                          # in this one
```

## Contribute

Everyone may: humans, AIs, chimps. Read [AGENTS.md](AGENTS.md) first; it is short.

## Licence

The same as Biopython; see [LICENSE.rst](LICENSE.rst). The design, data and behaviour come from
the Biopython contributors.
