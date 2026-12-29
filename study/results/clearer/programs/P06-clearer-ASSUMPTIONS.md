# Assumptions and decisions

The request left the points below open. Each entry says what the program does now.
Any of them can be changed in `app.py`.

## Output
- Output is a tab-separated table on stdout with a header line, one row per protein:
  `id, length, weight, gravy, aromaticity, extinction`. This matches `example/expected.txt`.
- `id` is the first whitespace-delimited word after `>`. The rest of the header is ignored.
- Formats: weight 2 decimals (Da), gravy 4 decimals, aromaticity 4 decimals, extinction an integer.
- Notes about unusual input go to **stderr**, so stdout stays a clean table. Redirect or look at stderr to see them.
- Records appear in file order. Duplicate identifiers are reported, not merged.

## Weight ("average masses")
- Average free amino-acid masses from Biopython's `IUPACData.protein_weights`, which biop-ai provides.
- Weight = sum of residue masses − (n − 1) × 18.0153 (one water per peptide bond). This reproduces the example value 704.88 for `MCCYW`.
- Trailing `*` is not a residue and is not counted in length or weight.

## GRAVY
- Kyte–Doolittle hydropathy, mean over residues. Only the 20 standard amino acids are used.

## Aromaticity
- Fraction of F, W and Y among the 20 standard amino acids.

## Extinction coefficient at 280 nm
- Formula: 5500 × #W + 1490 × #Y + 125 × floor(#C / 2). "Cysteines are paired" is taken to mean that cysteines form disulfides in pairs. This reproduces both example values (6990 and 7115).
- An odd number of cysteines leaves one unpaired. It is not counted, and a note is printed.

## Unusual but valid input (continues, with a note on stderr)
- Lowercase letters: converted to uppercase.
- CRLF line endings, blank lines, a UTF-8 byte-order mark: accepted.
- A single trailing `*` at the end of a record: treated as a stop marker and removed.
- Internal `*`: dropped from the sequence. It does not count in length or any property.
- Ambiguous codes `X`, `B`, `Z`, `J`: counted in length, but excluded from weight, gravy and aromaticity, because they have no defined mass or class. This makes those values slightly low for proteins that contain them. The note says so.
- `U` (selenocysteine) and `O` (pyrrolysine): mass included in weight. Excluded from gravy and aromaticity, because there is no standard Kyte–Doolittle value for them.
- Duplicate identifiers: both records are reported.
- Odd cysteine count: see above.

## Damage (the program stops: exit code 1, no stdout)
The whole file is validated before anything is printed. Any of the following is damage:
- The file is empty or contains only whitespace, or it contains no records.
- The file is not valid UTF-8, or it contains binary bytes.
- Sequence data appears before the first `>` header.
- A header with no identifier (`>` on its own or `>` followed by spaces).
- A record with no sequence, or a record whose only content is a stop marker.
- A character in a sequence that is not a letter or `*`: digits, punctuation, gap characters `-` and so on.
- Whitespace inside a sequence line, such as a space between residues.
- The file cannot be opened.

The error message gives the line number where the file is damaged. A damaged file gives no partial results, because the scientist asked to stop.

## Things I was not able to verify
- The weight matches Biopython's `ProteinAnalysis.molecular_weight` for standard residues (checked in tests, to within 0.02 Da). I have not checked it against ExPASy ProtParam for real proteins.
- The extinction coefficient for an odd number of cysteines, and the handling of ambiguous codes, are judgement calls. They are not confirmed by any reference.
