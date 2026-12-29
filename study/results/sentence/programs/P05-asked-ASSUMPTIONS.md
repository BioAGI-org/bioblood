# Assumptions and decisions

The request left the following open. This is what I decided.

## Input
- Each file holds exactly one FASTA record. Zero or several records is damage: stop.
- The sequence is a protein-coding sequence read from its first base, so codon 1 is bases 1-3.
- Both sequences must be the same length. A different length is damage: stop.
- The length must be a multiple of 3 (a whole number of codons). Otherwise it is damage: stop.
- Only A, C, G, T are accepted (case-insensitive). Any other character (N, gap `-`, IUPAC
  codes such as R or Y, digits, spaces inside the sequence) is damage: stop. An ambiguous base
  makes the codon, and so the effect, unknown, so I did not guess.
- Lowercase letters are read as uppercase. This is reported as a note.
- Only the first line of the FASTA header is used as an ID, and it is only shown in a note.

## Genetic code
- Standard (NCBI table 1) genetic code, including mitochondrial/alternative codes not used.

## Output
- stdout: a tab-separated table with the header `codon  reference  sample  change  effect`.
  One row per codon that differs. Codon numbers are 1-based, counted from the first base.
- Several base changes within one codon give one row (the codon as a whole is compared).
- `change` is `<reference aa><codon number><sample aa>`, e.g. `R3H`. A stop codon is shown as `*`.
- Effect classes:
  - `synonymous`: same amino acid. A stop codon changed to a different stop (e.g. TAA->TAG)
    also counts as synonymous.
  - `missense`: a different amino acid, neither side a stop.
  - `nonsense`: the sample codon is a stop, the reference codon is not (e.g. `A2*`).
  - `stop_lost`: the reference codon is a stop, the sample codon is not.
  - Frameshift and splice effects are not possible to detect in this comparison because
    lengths must match and sequences are coding-only.
- Output is always the table (header included) even with zero differences.

## Notes on odd but usable input (printed to stderr, program continues)
- First codon is not ATG.
- An internal stop codon in either sequence (listed by codon number).
- The last codon of either sequence is not a stop codon.
- Lowercase letters were present.
- No codon differences were found.

## Exit status
- 0: table written (notes may still have been printed).
- 2: wrong command-line arguments (argparse default).
- 3: damaged or unusable input (with a `STOP:` message on stderr, no table on stdout).

## Not done / not known
- No check that the sequence is the right gene or species.
- No reading frame other than frame 1.
- No handling of multi-record files (e.g. several genes or a multi-sample file).
- Effect is a simple protein-level prediction. It does not account for splicing, RNA
  effects, or protein stability.
