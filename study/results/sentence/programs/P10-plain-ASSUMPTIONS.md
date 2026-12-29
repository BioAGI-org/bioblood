# Assumptions and decisions

The request left these points open. Each one is a choice I made, not something the scientist said.

## Input
- The input is a FASTA file with one or more records. The id is the first word of the header, as in the example (`>p1` gives `p1`).
- Sequences are case-insensitive. Lowercase (soft-masked) bases are treated as the same bases as uppercase.
- Line breaks and whitespace are removed by the FASTA parser (Biopython `SeqIO`).
- Characters other than A, C, G, T (such as `N` or `-`) are counted in the sequence length, so they take up positions. They never match a base in the site, so a site cannot match across an `N`.
- The site is an IUPAC DNA string (`ACGT` plus `RYSWKMBDHVN`). Only the single-letter codes are accepted; no `U`. `N` in the site matches any of A, C, G, T.

## Offset and cut position
- `OFFSET` is the number of site bases before the cut. `G^AATTC` (EcoRI) is offset 1. This is the convention that reproduces `example/expected.txt`.
- Any integer is accepted, including 0, values past the end of the site, and negative values. This handles enzymes that cut outside their recognition site, such as BsaI (`GGTCTC`, offset 7).
- Cut positions are 0-based. A cut at `c` lies between base `c-1` and base `c`. The example gives cuts `4,14` for a site starting at 3 and 13.

## Strands
- A palindromic site (the same as its reverse complement) is searched on the top strand only, so it is not counted twice.
- A non-palindromic site is also searched on the bottom strand. A bottom-strand hit that starts at `s` is cut at `s + len(site) - offset`, which gives the same cut in top-strand coordinates.
- A window that matches on both strands counts as one site, but it can give two cuts. For example, `GRATTC` matches `GAATTC` on the top strand and on the bottom strand.

## Counting and cuts
- `sites` is the number of distinct recognition windows on the molecule, both strands included. Overlapping matches are all counted.
- Cut positions that coincide are reported once.
- Linear molecules: a cut at position 0 or at the molecule's end does not split anything, so it is not listed in `cuts`. The site is still counted in `sites`. This avoids zero-length fragments.
- Circular molecules (plasmids): sites that run across the origin are found. Cut positions are reported modulo the length, so they lie in `0..n-1`.
- Circular, no cuts: `cuts` is `-` and `fragments` is the full length.
- Circular, one cut: one fragment of the full length.

## Fragment sizes
- Fragment sizes are measured between top-strand cut positions, in bp. Sticky-end overhangs are not corrected for.
- The `fragments` column is sorted largest first. The example (`10,7,4`) shows this order.
- An empty sequence gives `sites` 0, and `-` for both `cuts` and `fragments`.

## Output and errors
- Output is tab-separated with a header line, as in the example. One line per record, in file order.
- An unreadable file gives an error on stderr and exit code 1.
- A `SITE` with characters outside the IUPAC set, or an empty site, gives a usage error and exit code 2.
- A topology other than `linear` or `circular` gives a usage error and exit code 2.
- A non-integer `OFFSET` gives a usage error and exit code 2.

## Not modelled
- Enzyme-specific behaviour such as methylation sensitivity, star activity, or dual-site cutting is not modelled. The program only applies the site and offset given on the command line.
- No check is made that the enzyme's named cut is correct for the site. The scientist must supply the right SITE and OFFSET for their enzyme.
