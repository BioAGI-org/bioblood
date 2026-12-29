# Assumptions and decisions

The request left the following open. This is what the program does and why.

## Input file
- **Format:** one primer per line, `name<TAB>sequence`, no header (as in `example/`).
  - A first line exactly `name<TAB>sequence` is accepted as a header and skipped (warning).
- **Damaged input stops the run** (exit status 1, error on stderr, **no table on stdout**). Damage means:
  - empty file, or no primer lines
  - NUL bytes, or not valid UTF-8
  - any line that does not have exactly two tab-separated fields
  - empty primer name or empty sequence
  - spaces or other whitespace inside or around a sequence
  - a blank line anywhere
  - any character other than A, C, G, T (after upper-casing). This includes IUPAC degenerate codes such as N, R, Y. A single nearest-neighbour Tm cannot be given for them, so the run stops rather than guess.
- **Accepted, with a warning:** lowercase bases (converted to upper case); Windows CRLF line endings; no newline at the end of the file.
- **Duplicates:** repeated primer names, and repeated sequences under different names, are warned about, not treated as damage.
- All-or-nothing: the table is written only after the whole file has been checked.

## Output
- Tab-separated, header `name	length	gc_percent	self_complementary	tm`, same order as the input. Matches `example/expected.txt` byte for byte.
- `length` is an integer. `gc_percent` and `tm` are shown to 2 decimal places.
- Warnings go to stderr, one per line, prefixed `warning:`, so they do not mix into the table.

## Chemistry
- **Tm method:** Biopython's `Tm_NN` (biop-ai fork) with the nearest-neighbour table `DNA_NN3` (Allawi & SantaLucia 1997), passed explicitly.
- **Conditions:** 50 mM Na+ (no K+, Mg2+, Tris or dNTPs), 25 nM of each strand (`dnac1 = dnac2 = 25`).
- **Salt correction:** `saltcorr = 5`, the entropy correction from SantaLucia.
- **Self-complementary correction:** when a primer is self-complementary, `Tm_NN` is called with `selfcomp=True`. This adds the symmetry term (`sym = (0, -1.4)` in the table) and uses the full 25 nM instead of the 12.5 nM effective concentration. I took this to be "the usual correction". The example's Tm for the self-complementary `site` primer (10.36) matches this setting.
- **No mismatch or template correction** (no target sequence was given).

## Definitions
- **GC content:** (count of G + C) / length × 100, over the whole primer.
- **Self-complementary:** the primer equals its own reverse complement over its full length (a perfect palindrome). Partial self-dimers (hairpins, or dimers with a 3' end overlap) are **not** checked. Say if you want that added.
- **Length:** number of bases after the file is read.

## Warnings (advisory, do not stop the run)
These thresholds are my rule-of-thumb choices, not from the request:
- length outside 15–35
- GC outside 40–60 %
- run of 4 or more identical bases
- no G or C in the last 5 bases at the 3' end
- Tm outside 40–75 °C (a warning that the nearest-neighbour value may be unreliable; very short or AT-rich oligos can give nonsense values, e.g. about −50 °C for `AAAAA`)
- self-complementary
- duplicate names or sequences
- lowercase bases, CRLF line endings, missing final newline

## Not done
- No command-line options beyond the input file path. There is no option to change salt, primer concentration, or thresholds.
- No output file option; output goes to stdout.
