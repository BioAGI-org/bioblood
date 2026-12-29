# Assumptions and decisions

The request left the following open. Each row is what the program does and why.

## Calculations

| Question | Decision |
|---|---|
| Molecular weight | Average isotope masses, via Biopython `ProteinAnalysis.molecular_weight()`. Includes one water per chain. Reported in Da with 2 decimals. |
| GRAVY | Mean Kyte-Doolittle hydropathy over all residues (Biopython `gravy()`). 4 decimals. |
| Aromaticity | (F + W + Y) / length. 4 decimals. |
| Extinction coefficient at 280 nm | 5500 × W + 1490 × Y + 125 × floor(C / 2), i.e. cysteines assumed paired as cystines (the "C pairs" value from ProtParam). Integer. |
| Length | Number of residues used in the calculation: the trailing stop `*` is not counted. |
| Stop codon `*` at the end | Removed. This matches the example output (`two`: 5 residues, weight 704.88). |
| Internal `*` | Warning on stderr; removed before calculation, so it does not count towards length. |
| Ambiguous residues X, B, Z, U, O | Warning on stderr. Weight and GRAVY are reported as `NA`, because they need residue masses and hydropathy values that this program does not have. Length, aromaticity and extinction are still computed (aromaticity counts them in the length; extinction ignores them). |
| Odd number of cysteines | Warning on stderr. The unpaired one is ignored in the extinction coefficient. |

## What counts as a damaged file (program stops)

The program stops and writes nothing to stdout. It prints the reason on stderr and exits with status 1. The whole file is checked before any output is written.

- File empty, not UTF-8 text, or has no `>` record at all.
- Sequence data before the first `>` header.
- A header line with no identifier (just `>`).
- A record with no sequence lines (truncated file).
- A record whose residues are empty after removing the stop (e.g. only `*`).
- A character in a sequence line that is not a letter of the 20 standard residues, X, B, Z, U, O, or `*`. This includes digits, `-`, `.`, and letters such as J.
- Whitespace inside a sequence line.

Missing file or no argument: exit status 2 with a usage message.

## Tolerated, with a warning on stderr (program continues)

- Lower-case residues: converted to upper case.
- Windows (CRLF) line endings.
- Blank lines.
- A byte-order mark at the start of the file.
- Duplicate identifiers: all records are still reported.
- Ambiguous residues, internal stops, odd cysteine counts (above).

## Output

- Tab-separated, one header line, then one row per record, in file order.
- Columns: `id length weight gravy aromaticity extinction`.
- `id` is the first whitespace-separated word of the header.
- All warnings go to stderr, so stdout can be redirected to a file and stays a clean table.

## Known limitations

- Weight uses Biopython's average-mass table. ExPASy's ProtParam differs by a few hundredths of a Da on some sequences (ubiquitin: 8564.74 here vs ~8564.8 on ExPASy).
- Cystine count assumes every pair of cysteines forms a disulfide. Real proteins may not; the value is an upper bound in that case.
- Only the "cystines" extinction value is reported. The value for fully reduced cysteines (no disulfides) is not given.
