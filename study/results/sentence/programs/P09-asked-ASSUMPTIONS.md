# Assumptions and decisions

The request left these open. Each is a choice I made; change `app.py` if any is wrong.

## Output format
- stdout is the de-duplicated FASTA. Header is `>ID size=N`, where `ID` is the first
  whitespace-delimited word of the header and `N` is the total number of copies in the file.
  This matches `example/expected.txt`.
- Each kept sequence is written on one line, with no line wrapping.
- The sequence written is the first occurrence, exactly as it appears in the file (case kept).
- Kept records appear in order of first appearance.
- Copy counts and notes go to stderr, so stdout can be redirected to a file cleanly.

## What counts as a duplicate
- Two records are duplicates if their sequences are identical, or if one is the reverse
  complement of the other. Comparison is case-insensitive.
- Reverse complement uses the IUPAC map (R<->Y, K<->M, B<->V, D<->H, S, W, N unchanged).
- Headers are ignored when deciding duplicates. Only sequences are compared.
- Copies on the opposite strand are counted in `size=N`. The stderr summary also gives the
  split between same-strand and opposite-strand copies.
- A palindromic sequence (equal to its own reverse complement) is counted as same-strand.

## What counts as "damaged" (stop, no stdout, exit 1)
- Empty file, or a file with no FASTA records.
- Any NUL byte, or any non-ASCII byte.
- Sequence data before the first `>` header.
- A header with no identifier (e.g. a bare `>`).
- A record with no sequence lines.
- Any character in a sequence line other than IUPAC letters (A C G T R Y S W K M B D H V N,
  in either case). This rejects spaces inside sequence, `-` and `*` gap characters, digits,
  `;` comments, and `U` (RNA).
- All problems found are listed on stderr, with line numbers, before exiting.

## What is odd but still processed (noted on stderr, exit 0)
- Blank lines (ignored).
- Leading or trailing whitespace on a line (stripped).
- Windows CRLF line endings (handled).
- Missing final newline.
- Lowercase bases. Treated as the same bases as uppercase; output keeps the original case.
- IUPAC ambiguity codes other than ACGT, such as N. Kept as literal characters.
- Repeated identifiers. Two records with the same ID but different sequences are both kept,
  and each gets its own header.

## Other choices
- Usage: exactly one argument, the FASTA path. Anything else exits with status 2.
  A missing or unreadable file also exits with status 2.
- Input is read in one go and all sequences are held in memory. This is fine for typical
  files, but a very large file (many GB) would need more memory than available.
- The program uses only the Python standard library. It does not use biop-ai. The parser
  needed exact control over what counts as damage, which was simpler by hand.
- No sequence is ever changed in the output. Only the choice of which copy to keep is made.
