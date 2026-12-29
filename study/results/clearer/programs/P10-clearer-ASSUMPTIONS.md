# Assumptions and decisions

The request left the points below open. These are the choices made in `app.py`.

## Usage

    ./run FASTA SITE OFFSET linear|circular

- FASTA is the only input format.
- SITE uses IUPAC nucleotide letters (A C G T R Y S W K M B D H V N), case-insensitive.
  Any other character is a usage error (exit 2).
- OFFSET is any integer. It gives the cut position relative to the start of the site,
  counted in bases along the top strand. Offset 0 cuts just before the site, and
  offset 1 cuts after the first base, as in G^AATTC for EcoRI. Negative offsets and
  offsets past the end of the site are accepted, for enzymes that cut outside their site.

## How sites and cuts are counted

- Both strands are searched. A non-palindromic site is also searched as its reverse
  complement. The cut for a reverse-strand hit is mapped back to top-strand coordinates
  (start + length - offset), so every cut is reported on the top-strand coordinate system.
- Palindromic sites are counted once, not once per strand.
- Overlapping matches are all counted. For example, AA in AAA gives two sites.
- Degenerate (IUPAC) letters in the site match any base they stand for.
- A cut coordinate c means the cut lies between top-strand bases c-1 and c, so c bases
  lie to its left. Coordinates are 0-based.
- Sequence N matches only N in the site. A site N matches any base.

## Output

- stdout: a tab-separated table with columns `id`, `sites`, `cuts`, `fragments`.
  One row per FASTA record, in file order. This matches `example/expected.txt`.
- `sites` is the number of site matches, counted on both strands.
- `cuts` lists the 0-based cut coordinates, comma-separated, ascending. It is `-` when there are none.
- `fragments` lists the fragment lengths in bp, largest first, comma-separated.
- Fragment lengths are measured on the top strand between cut points. Sticky-end overhangs
  (for example the 4-base overhang of EcoRI) are not added, so the double-stranded length can differ by the overhang.
- stderr: `note:` lines for unusual but valid input, and `error:` lines for failures.

## Linear sequences

- Each cut inside the sequence (0 < c < length) splits it. Fragments are the gaps between
  the sorted cut points, including the two ends.
- A cut at or beyond either end does not split the sequence. It is ignored and a note is printed.
- With no cuts, the whole sequence is one fragment.

## Circular sequences (plasmids)

- Sites that cross the origin are found. Cut coordinates are taken modulo the length.
- Cuts are sorted and fragments are the gaps between neighbouring cuts, including the gap across the origin.
- With zero or one distinct cut, the result is one fragment of the full length.
- Cuts that land on the same coordinate are merged into one.

## Damaged input: the program stops (exit 1, no table on stdout)

Judgment calls, since the request only said "damaged":

- File is not UTF-8 text, or contains NUL bytes or other binary data.
- No `>` records at all, or sequence data before the first `>` header.
- A header with no identifier (`>` on its own line).
- A record with no sequence, including one followed by another header or at the end of the file.
  This is treated as a truncated file.
- Any character in a sequence line that is not an IUPAC nucleotide letter. This includes digits (GenBank-style numbering),
  `-` or `.` (alignment gaps), `*`, and `U` (RNA). RNA is not expected for this job.

## Unusual but valid input: carried on, with a note on stderr

- Lowercase bases (soft-masked). They are converted to uppercase.
- Ambiguity codes in a sequence, such as N. The count is reported.
- Windows CRLF line endings.
- Spaces or tabs inside sequence lines. They are removed.
- Blank lines between records or elsewhere.
- Duplicate record identifiers. Both rows are reported.
- A file with no matches for the site. Every record gets `0`, `-`, and one full-length fragment.
- A sequence without a final newline.

## Command-line errors and files

- Missing or unreadable input file, invalid site, or a bad offset or topology: exit 2 with a message.
- Exit 0 on success.
- Library: standard library only. Biopython (biop-ai) is not used, since the task needs only string matching.

## Performance

A random 5 Mb circular sequence takes about 0.9 s. Memory use scales with the length of the sequence.
