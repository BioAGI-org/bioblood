# Assumptions and decisions

The request left these open. Here is what the program does for each.

## Cut positions and output
- **Coordinates are 0-based.** A site found starting at position `s` is cut at `s + OFFSET`. The cut lies between base `cut-1` and base `cut`. The example confirms this: `GAATTC`, offset 1 gives cuts at 4 and 14 for `p1`.
- **Cuts are listed** as a comma-separated list, sorted ascending. `-` means no cut.
- **Fragments are listed** in descending size, comma-separated. They are reported in bp, and their sum always equals the sequence length.
- **Site count** (`sites`) counts every site occurrence, on both strands. Overlapping occurrences are all counted.
- **Header:** the first word of the FASTA header is the id.

## Sites
- **Both strands are searched** for non-palindromic sites (for example `GGATG`). A reverse-strand hit cuts at `s + len(SITE) - OFFSET` in top-strand coordinates. So OFFSET is always measured from the 5' end of the site as written on the strand where it is found.
- **Palindromic sites** (for example `GAATTC`) are counted once, using the forward-strand cut.
- **IUPAC ambiguity codes** in the site are supported (`N`, `R`, `Y`, and so on).
- **Lower-case** site letters and sequence letters are accepted and converted to upper case.
- **Offsets outside the site** are accepted with a note, because some enzymes cut away from their recognition site. For example, `BsaI` cuts 1/5 nt outside `GGTCTC`.

## Circular and linear molecules
- **Circular:** a site may span the origin. A circular molecule with 0 or 1 cuts is reported as one fragment equal to the whole length. Cut positions are taken modulo the length.
- **Linear:** only sites lying fully inside the sequence count. Cuts that land at position 0 or at the end (or are otherwise outside the molecule) are ignored, with a warning on stderr.

## Damaged input (program stops, no stdout)
The program stops with exit status 1, prints `ERROR:` to stderr, and writes nothing to stdout. A partial table could be mistaken for a complete one. This applies to:
- a missing, unreadable, or non-UTF-8 file;
- an empty file, or one that does not begin with `>`;
- a file with no FASTA records;
- a record with an empty header or no sequence (truncated file);
- any character in a sequence that is not an IUPAC nucleotide code (digits, `-`, `*`, spaces inside a line, and so on);
- an invalid site (characters that are not IUPAC codes, or an empty site).

## Odd but not fatal (warnings on stderr)
- Ambiguous bases in a sequence (`N` and other IUPAC codes). A site that overlaps them only matches if the site has the same ambiguity code.
- Duplicate record ids in the file.
- A sequence shorter than the site (reported as no sites).
- Linear cuts ignored at the molecule ends.
- Two sites sharing a cut position (the cut is counted once).

## Other choices
- Exit status is 0 on success and 1 on any input error.
- No external libraries are used beyond Biopython (biop-ai), which parses the FASTA. Validation is done on top of it, because Biopython accepts empty records and digits silently.
- Circular and linear topology must be given explicitly. Topology is not read from the file.
