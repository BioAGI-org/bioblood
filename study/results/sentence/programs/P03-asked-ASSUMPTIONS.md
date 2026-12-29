# Assumptions and decisions

The request left the following open. These are the choices made.

## Input format
- The input has no header line: each line is `NAME<TAB>SEQUENCE`, as in `example/primers.tsv`.
- Exactly two tab-separated fields per line. Any other number is treated as damage.
- Names may contain spaces. Leading and trailing spaces are removed (with a warning).

## What counts as "damaged" (stop, exit 1, no stdout)
The whole file is checked before anything is printed. Any of these stops the run:
- contains NUL bytes, or is not valid UTF-8 (binary or corrupt);
- empty file, or no primer lines;
- a line with a wrong number of tab-separated fields;
- an empty name or an empty sequence;
- a sequence containing anything other than A, C, G, T (case-insensitive). This includes
  ambiguity codes (N, R, Y, ...), `U` (RNA), spaces inside a sequence, and digits.
  Tm_NN cannot evaluate these, so degenerate primers are rejected rather than guessed at.
- A header line (for example `name<TAB>sequence`) would fail the A/C/G/T check and stop the run.

## Odd but accepted (reported on stderr as `warning: ...`, processing continues)
- Lower-case sequence (converted to upper case).
- Windows (CRLF) line endings; stray carriage returns.
- Blank lines (skipped).
- Leading/trailing spaces around name or sequence (removed).
- Duplicate primer names (both rows are still reported).
- Length under 15 nt (Tm less reliable) or over 40 nt.
- GC content outside 40–60%.
- Self-complementary (palindromic) sequence.

These thresholds (15, 40, 40%, 60%) are my choice; the request gave none.

## Calculations
- **Length**: number of bases.
- **GC content**: (G+C)/length × 100, shown to 2 decimals.
- **Self-complementary**: the sequence equals its own reverse complement (a perfect palindrome).
  The request did not say whether partial self-complementarity (e.g. 3'-end dimers) should count.
  It does not. Only full palindromes are flagged.
- **Tm**: Biopython `Bio.SeqUtils.MeltingTemp.Tm_NN` with the default `DNA_NN3` table
  (Allawi & SantaLucia 1997), `dnac1=25`, `dnac2=25` nM, `Na=50` mM, and the default salt
  correction (method 5). No Mg²⁺, K⁺, Tris, dNTP or oligo-specific corrections.
- **Self-complementary correction**: the usual one, as implemented in Tm_NN. For a self-complementary
  primer, the symmetry term is added and only `dnac1` is used as the strand concentration
  (not the `dnac1 - dnac2/2` form). Verified against the example: `AAGAATTCTT` gives 10.36, which
  matches the expected output.
- Tm is computed for the primer alone against its perfect complement (no mismatches or dangling ends).

## Output
- stdout: a TSV with header `name, length, gc_percent, self_complementary, tm`, rows in file order.
  The example output is reproduced exactly.
- Numbers are written to 2 decimal places.
- Warnings and errors go to stderr, so stdout remains a clean table.
- Usage errors exit 2. Unreadable file exits 1.

## Not done
- No check for primer-dimer or hairpin formation beyond the full-palindrome test.
- No check for runs or repeats, 3'-end stability, or GC clamp.
- No support for degenerate bases, RNA, or modified nucleotides.
