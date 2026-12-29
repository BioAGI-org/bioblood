# Assumptions and decisions

The request was read as: `./run primers.tsv` checks each primer and writes a TSV table to stdout in the same format as `example/expected.txt`. The example output is reproduced exactly.

## Input format
- One primer per line: `name<TAB>sequence`. No header is expected. A first line `name<TAB>sequence` (any case) is accepted as a header and skipped.
- Blank lines are skipped (with a note on stderr). Windows CRLF line endings are accepted. A missing final newline is fine.
- Leading/trailing spaces around the name and sequence are stripped.

## What counts as damage (stop, exit code 1, nothing on stdout)
- File not readable, contains NUL bytes, or is not valid UTF-8.
- A line that does not have exactly two tab-separated fields.
- An empty primer name or empty sequence.
- A sequence with characters that are not nucleotide codes (anything outside `ACGTUN` plus the IUPAC codes `RYKMSWBDHV`). This includes digits, internal spaces, `-`, and inosine `I`. I treated `I` as damage because the request did not mention it and it is not a standard primer character.

## Unusual but valid (carry on, note on stderr)
- Lower-case letters: converted to upper case.
- `U` (RNA): treated as `T`.
- IUPAC degenerate codes (for example `N`, `R`, `Y`): common in degenerate PCR primers. Length, GC and self-complementarity are computed. **Tm is reported as `NA`**, because the nearest-neighbour calculation needs plain A/C/G/T. The scientist should be aware of this.
- Duplicate primer names: both rows are reported.
- A file with no primers: only the header line is written.
- A single-base primer: Tm is `NA`.
- Very short oligos (for example 2 bases) give a calculated Tm below 0 °C. The number is printed as calculated, with a note that it is not meaningful.

## Calculations
- **Length**: number of bases after cleaning.
- **GC percent**: count of G and C divided by length, times 100, to 2 decimals. Degenerate codes are not counted as GC (for example `S` is not counted), so the GC figure for degenerate primers is a lower bound.
- **Self-complementary**: `yes` when the sequence equals its own reverse complement (a palindrome), using the IUPAC-aware complement. This is the usual definition for a primer that can form a self-dimer through its ends. It does not test for partial self-complementarity.
- **Tm**: `Bio.SeqUtils.MeltingTemp.Tm_NN` from biop-ai with:
  - `DNA_NN3` table (Allawi & SantaLucia 1997),
  - `dnac1=25`, `dnac2=25` (25 nM of each strand),
  - `Na=50` (mM sodium), no Mg/K/Tris/dNTP,
  - `saltcorr=5` (the default salt correction in Biopython, which is the one that reproduces the example values),
  - `selfcomp=True` for self-complementary primers. This is the usual correction: the concentration term uses the single strand concentration and the symmetry term is added. The `dnac2` value is then ignored.
- I chose these settings by checking which combination reproduces both example Tm values (49.20 and 10.36). Other combinations, such as `DNA_NN4` or other salt methods, do not.
- Output numbers use 2 decimal places.

## Output
- stdout: TSV with the header `name, length, gc_percent, self_complementary, tm`.
- stderr: notes and errors.
- Input is fully checked before anything is printed, so a damaged file never produces partial output.
- Exit code 0 on success, 1 on damage or unreadable file, 2 on wrong arguments.
