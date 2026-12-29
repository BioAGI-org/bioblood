# Assumptions and decisions

The request left the points below open. Each entry says what the program does.

## Input
- **Format:** FASTA only. The record id is the first word of the header line.
- **Damaged file (stop):** the program stops with exit status 2 and prints nothing to stdout. It stops for:
  - the file cannot be read, or is not plain ASCII (binary);
  - sequence data before the first `>` header;
  - a header with no identifier;
  - a record with no sequence;
  - no records at all;
  - any character in a sequence line other than `A C G T N` and the IUPAC ambiguity codes `R Y S W K M B D H V` (so digits, spaces, `-`, `*`, and `U` all stop it);
  - an empty SITE, a SITE with non-IUPAC letters, an OFFSET that is not an integer, or a topology other than `linear` / `circular`.
- The whole file is checked before anything is printed.
- Blank lines are ignored. Windows line endings are accepted.

## Warnings (stderr, program continues)
- Lowercase bases (soft-masked sequence) are treated as uppercase, and a warning is given.
- `N` and other ambiguity codes in a sequence are allowed, with a warning. A site overlapping one of them does not match, so it may be missed.
- A duplicate record id is reported, and both records are processed.
- A sequence shorter than the site has no sites.
- A zero-length fragment is dropped and reported.
- A cut that lies outside the molecule, or exactly at an end, is ignored and reported.
- A non-palindromic site is noted, and the strand handling below is explained.
- A record with no sites is reported.

## Cutting
- **Cut position:** a site starting at 0-based position `s` is cut at `s + OFFSET`. The cut is the boundary before top-strand base `s + OFFSET`. Example: `G^AATTC` is OFFSET 1. Output cut positions are 0-based.
- **OFFSET range:** any integer is accepted, including negative values and values beyond the site length. This allows for enzymes that cut outside their recognition site.
- **Overlapping sites:** every occurrence is counted, including overlapping ones (for example `GG` in `GGG`).
- **Strands, palindromic site:** matched on the given (top) strand only, with one cut per site. This matches `example/expected.txt`. Note that a real palindromic enzyme cuts both strands, which would give two cut positions per site. The example convention is followed, not the chemistry.
- **Strands, non-palindromic site:** matched on both strands. A reverse-strand match at `s` gives a cut at `s + (len(site) - OFFSET)` in top-strand coordinates. This is my choice, since otherwise sites on the other strand would be missed.
- **IUPAC in the site:** supported (for example `GANTC`), matched by expanding each letter to its bases.

## Linear vs circular
- **Linear:** only sites that lie fully inside the sequence are counted. Fragments are the gaps between `0`, the cuts, and the sequence length.
- **Circular:** the sequence is searched across the origin, so a site spanning the end/start junction is found. Fragments include the wrap-around piece. No cuts means one fragment of the full length. One cut also gives one fragment of the full length.

## Output
- Tab-separated, with the header `id	sites	cuts	fragments`, as in `example/expected.txt`.
- `sites` is the number of site matches. For a non-palindromic site this includes both strands.
- `cuts` are sorted ascending, separated by commas. `-` means no cuts.
- `fragments` are sorted largest first, separated by commas. Fragments sum to the sequence length, and the program checks this in the tests.
- Warnings go to stderr. The table goes to stdout only.

## Not handled
- DNA methylation sensitivity, star activity, incomplete digestion, and double-strand cut offsets.
- Several enzymes at once.
- GenBank, EMBL, or other formats (FASTA only).
- Gapped or aligned sequences (a `-` is treated as damage).
- RNA (`U` is treated as damage).
