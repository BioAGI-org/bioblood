# Assumptions and decisions

The request left these points open. This is what the program does for each.

## What counts as a duplicate
- Two records are duplicates if their sequences are identical or are reverse complements of each other.
- Comparison ignores case. U is treated as T, so an RNA copy matches its DNA equivalent.
- IUPAC ambiguity codes (N, R, Y, ...) are complemented properly (for example R -> Y). Two sequences are only duplicates if their codes match exactly after that.
- A palindromic sequence (identical to its own reverse complement) counts as "same strand", not "opposite strand".
- Headers and descriptions are ignored when comparing. Only the sequence matters.

## Output
- Output is FASTA on stdout, or to a file with `-o FILE`.
- Each kept record is written as `>ID size=N`, where ID is the first word of the header and N is the total number of copies in the group, counting both strands. This matches `example/expected.txt`.
- The first occurrence is kept. Its sequence is written exactly as it was in the input (case and characters unchanged), and records keep their input order.
- Sequences are written on one line each, with no wrapping. The example output also has one line per sequence.
- The header description (for example "first" in `>a first`) is dropped, as in the example.

## Summary and oddities
- A summary goes to stderr: how many records were read and how many were unique, then each group that had copies, split into same-strand and opposite-strand counts.
- Oddities go to stderr as `odd: ...` lines. They do not stop the run. Oddities reported:
  - CRLF line endings, trailing whitespace, blank lines, and a missing final newline
  - mixed case, or a sequence entirely in lower case
  - ambiguity codes (N, R, Y, ...) and all-N sequences
  - both T and U in one sequence
  - the same identifier used by more than one record

## Damaged input (stop, nothing written to stdout)
The program stops with exit status 1 and prints `DAMAGED: ...` to stderr when:
- the file is empty, or has NUL bytes, or contains non-ASCII bytes
- the file has no `>` header at all, or sequence data appears before the first header
- a header is empty (`>` with no identifier)
- a record has no sequence lines (this usually means a truncated file)
- a sequence line contains characters other than nucleotide codes. This covers gaps (`-`), spaces inside a sequence, digits, and protein letters such as E, F, L, Q. A protein FASTA therefore counts as damaged.

Exit status 2 is used for a file that cannot be read.

## Other choices
- Only the standard library and Biopython (`Bio.Seq`, for reverse complement) are used.
- The DNA/RNA check is a character check only. A short or odd-looking sequence that uses only ACGT is not flagged as protein-like.
- Sequences of length zero cannot occur. Such records are treated as damaged.
