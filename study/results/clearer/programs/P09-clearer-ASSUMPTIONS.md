# Assumptions and decisions

The request left these open. Each entry gives what I decided.

## Input and what counts as damage

- **Nucleotide only.** Allowed sequence characters are the IUPAC nucleotide codes
  (`ACGTU` plus `NRYSWKMBDHV`), in either case. Anything else is damage, including
  protein letters such as `L`, digits, internal spaces, and `*`. Non-ASCII bytes are damage.
- **Damaged, so stop:** empty file or no `>` headers; sequence data before the first header;
  a header with no sequence (this includes a file cut off after a header); invalid characters.
  On damage the program writes nothing to stdout, prints the line number and reason to stderr, and exits 1.
- **Unusual but valid, so carry on and report on stderr:**
  - Windows (CRLF) line endings.
  - Blank lines.
  - No newline at end of file.
  - Lowercase bases (compared case-insensitively).
  - Alignment gaps `-` and `.` (kept as characters, and they count in comparisons).
  - Leading or trailing whitespace on a line (removed).
  - Old-style `;` comment lines (ignored).
  - A header with no identifier.
  - Duplicate identifiers with different sequences (both kept).
- **Wrapped sequences** (one record over several lines) are joined into one sequence.
- **Missing file:** exit 2, message on stderr.

## Duplicates

- **Duplicate** means identical after case folding, or equal to the reverse complement.
  The reverse complement is taken with `Bio.Seq.reverse_complement` (biop-ai), so IUPAC codes complement correctly.
- **Which copy is kept:** the first one in the file, with its original sequence text (including its case and orientation).
  Groups are output in order of first appearance.
- **Palindromes** (a sequence equal to its own reverse complement) are a single group. Copies are counted as "same strand".
- **RNA:** `U` and `T` are not distinguished when reverse-complementing. For example, `ACGU` and `ACGT` are treated as the same sequence on the same strand (rc of `ACGU` is `ACGT`). This is an edge case I did not look into further.

## Output format

- **Header:** `>ID size=N`, where `ID` is the first whitespace-delimited word of the first copy's header, and `N` is the total copies in its group (both strands).
  This follows the example, where the description `first` was dropped.
  If the identifier is empty, the header is `>size=N`.
- **Sequence:** one line per sequence, with no wrapping at a fixed width. The example has short sequences on one line, so I took that as the layout.
- **Stdout** contains only the FASTA. **Stderr** holds the report: total counts, copies per kept sequence (`N copies (same strand, opposite strand)`), and the unusual-but-valid notes.
  The report is only printed for groups with duplicates. With very large inputs it is long.

## Other

- **Command line:** exactly one argument (the file). Other arguments print usage and exit 2.
- **Exit codes:** 0 success, 1 damaged file, 2 usage or I/O error.
- **Performance:** the whole file is read into memory. A 100,000-record file ran successfully. I did not record its timing.
