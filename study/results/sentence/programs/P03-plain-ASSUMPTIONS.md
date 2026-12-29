# Assumptions and decisions

Things the request left open, and what the program does about each.

## Input format
- The input is a TSV with one primer per line: `name<TAB>sequence`, as in `example/primers.tsv`.
  There is no header in the example. A header line `name<TAB>sequence` is accepted and skipped.
- Blank lines and lines starting with `#` are ignored.
- Lines may be tab- or space-separated. Columns after the first two are ignored.
- Sequences are case-insensitive (`acgt` is read as `ACGT`).
- Any character other than A, C, G, T (for example N, U, or IUPAC codes) is an error.
  The program reports every bad line and writes nothing to stdout, rather than
  producing a partial table.
- A sequence shorter than 2 nt is an error. Empty input (no primers) is an error.
- A missing or unreadable input file is an error (exit code 1).
- `-` as the file name reads from stdin.

## Output
- Tab-separated, to stdout, with the header `name length gc_percent self_complementary tm`.
  This matches `example/expected.txt` byte for byte.
- `gc_percent` is (G+C)/length × 100, shown to 2 decimals.
- `tm` is shown to 2 decimals, in °C.

## Melting temperature
- Method: nearest-neighbour, Allawi & SantaLucia (1997) parameters.
  In Biopython this is the table named `DNA_NN3`. Its own comment says "Allawi and SantaLucia (1997)".
  `DNA_NN4` in the library is the 2004 SantaLucia & Hicks table, so it is not used.
- Conditions: 50 mM sodium (`Na=50`), 25 nM of each strand (`dnac1=dnac2=25`).
- Salt correction: Biopython's default (`saltcorr=5`). The request did not name a salt correction,
  so I used the library default.
- Self-complementary primers: the "usual correction" is taken to be the SantaLucia symmetry term
  (ΔS += −1.4 cal/K/mol, table entry `sym`) with the strand concentration counted once
  (`dnac2` ignored). This is Biopython's `selfcomp=True`.
- I checked these settings against `example/expected.txt`. Both the non-palindrome (49.20 °C) and the
  palindrome `AAGAATTCTT` (10.36 °C) match exactly.

## Self-complementary
- Defined as: the sequence equals its own reverse complement (a palindrome).
  The request does not say whether self-dimers (3'-complementarity between two copies) should be
  checked. I did not check them. The example's expected output is consistent with the palindrome definition.
- Odd-length primers can never be self-complementary under this definition, so they always report `no`.

## Short primers
- Primers shorter than 8 nt are still computed, but a warning goes to stderr. Nearest-neighbour Tm is
  not meaningful for oligos this short. For example, `ACGT` gives a negative Tm.

## Not done
- No per-primer dimer, hairpin, or 3'-end analysis. None was requested.
- No output file option. Output goes to stdout; redirect with `>` if a file is wanted.
