# Assumptions

What the request left open, and what I decided.

- **Cut position.** OFFSET is counted from the first base of SITE as written.
  A cut at offset 1 of GAATTC falls after the G, as in the example.
- **Cut number.** A cut is reported as the number of bases to its left
  (1-based position of the last base before the cut). The example gives 4 and 14
  for a cut after base 4 and after base 14.
- **Both strands.** Non-palindromic sites are also searched on the reverse
  strand. For a reverse-strand match, the cut is counted from the site's 5' end
  on the bottom strand. Palindromic sites are counted once.
- **One cut per site.** Staggered cuts on the two strands are not modelled;
  each site gives one cut position.
- **Ambiguous bases.** IUPAC codes in SITE are allowed (e.g. N, R, Y).
  Sequence letters are taken as they are; a site does not match an N in the sequence.
- **Lowercase.** Sequences are upper-cased before searching.
- **Linear ends.** A cut at position 0 or at the end of the sequence does not
  make a fragment, so it is not listed in the cuts column.
- **Circular.** Sites that cross the origin are found. Cuts are listed in
  ascending order and fragments wrap around the origin. With no cuts, the
  whole circle is one fragment.
- **No sites.** The cuts column shows `-`. The fragments column shows the
  whole length (or `-` for an empty sequence).
- **Output.** One row per FASTA record, in file order. Fragment sizes are sorted
  largest first, as in the example. The header row is always printed.
- **Errors.** A missing file, or a SITE with non-IUPAC letters, prints a message
  and exits with status 2. A bad or missing argument exits with status 2 (argparse).
- **Site longer than the sequence.** No sites are found.
