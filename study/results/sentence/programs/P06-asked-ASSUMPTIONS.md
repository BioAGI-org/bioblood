# Assumptions and decisions

The request left these open. Each one is a choice I made; change `app.py` if you want otherwise.

## Output
- Result is a tab-separated table on stdout: `id length weight gravy aromaticity extinction`, one row per protein, in file order. This matches `example/expected.txt`.
- Weight is in Da with 2 decimals, GRAVY and aromaticity with 4 decimals, extinction as an integer, in M^-1 cm^-1.
- Warnings about odd (but not fatal) input go to stderr, so stdout stays a clean table.

## Calculations
- **Molecular weight:** average isotopic masses, via Biopython `ProteinAnalysis.molecular_weight()` (water included, no monoisotopic).
- **GRAVY:** Kyte-Doolittle scale, sum over residues divided by length (Biopython default).
- **Aromaticity:** (F + W + Y) / length.
- **Extinction coefficient at 280 nm:** 5500 per Trp + 1490 per Tyr + 125 per cystine, with cysteines assumed paired, so cystines = floor(Cys / 2). Taken from Biopython `molar_extinction_coefficient()[1]`.
- **Length** is the residue count after removing a trailing stop codon (see below).

## Trailing stop codon
- A single `*` at the very end of a sequence is removed, with a warning. The example file has `MCCYW*` and expects length 5.

## What counts as "damaged" (stop, print nothing to stdout, exit 1)
- Empty file, or a file that is not valid UTF-8 text, or contains NUL bytes.
- Sequence data before the first `>` header.
- A record with an empty identifier (`>` alone), or with no sequence, or a sequence that is only `*`.
- An internal `*` (not at the end): treated as a translated gene or corruption.
- Any character that is not one of the 20 standard amino acids, after upper-casing and removing a trailing `*`. This includes digits, punctuation, and the ambiguity codes B, Z, X, U, O, J. I chose to stop rather than guess, because the weight and the other numbers cannot be computed reliably for these residues.
- No records found.
- Missing or unreadable file, or a wrong number of arguments (exit 2 for usage).

## Odd but not fatal (warning on stderr, processing continues)
- Lowercase residues: converted to upper case.
- Trailing `*` removed.
- Odd number of cysteines: one is unpaired and is not counted in the extinction coefficient.
- Duplicate identifiers: reported; all records are still output.
- Windows (CRLF) or old Mac (CR) line endings: accepted.
- Leading/trailing whitespace or embedded spaces/tabs in sequence lines: accepted, with a warning.

## Not handled
- A truncated file that still ends on a clean record cannot be detected.
- Sequences of length 0 after cleaning are rejected as damaged, not reported as zero rows.
