# Assumptions and decisions

The request left these open. Each is a decision I made; change any of them and tell me.

## What is computed

- **Alignment:** Smith-Waterman local alignment (Biopython `PairwiseAligner`, `mode="local"`), score only.
- **Matrix:** BLOSUM62 from `blosum62.txt` in this folder. On load, the program checks that the letters are the expected 24 (`ARNDCQEGHILKMFPSTWYVBZX*`) and that the matrix is symmetric. If either check fails, it stops.
- **Gap cost:** a gap of length n costs 11 + (n − 1) × 1, i.e. open score −11, extend score −1. I checked that biop-ai uses this convention. The request's "11 for its first letter and 1 for each letter after that" reads this way.
- **Score:** the raw integer local alignment score. No bit scores, E-values or normalisation.
- **Ranking:** highest score first. Ties keep the order they have in the database file. Ranks are 1, 2, 3 … even when scores tie.
- **Identifier:** the first word after `>` in the header.

## Command line

- `./run QUERY DATABASE TOP`. TOP must be a whole number of at least 1; anything else is a usage error (exit status 2).
- If TOP is larger than the database, all sequences are listed and a note says so.
- **Output:** on stdout, a tab-separated table with the header `rank	id	score`, the same format as `example/expected.txt`. Notes go to stderr, so the table stays clean for piping.

## Damaged input: stop, print an error, no table, exit status 1

Applies to the query and the database alike.

- File missing or unreadable.
- Empty file, or no `>` records at all.
- Sequence text before the first `>` header.
- A header with no identifier.
- A record with no sequence lines (read as a truncated file), or one that is empty once gaps are removed.
- Any character in a sequence that is not a letter, `*` or `-`: digits, spaces inside a sequence, punctuation, or non-ASCII.
- NUL bytes or non-UTF-8 bytes (binary or corrupted).
- A damaged BLOSUM62 file.

## Odd input: carry on, but report it on stderr

- Blank lines (ignored), Windows CRLF line endings, and a UTF-8 byte-order mark (removed).
- Lower-case residues: converted to upper case.
- `J`, `O`, `U`: not in BLOSUM62, so scored as `X`. (Leucine/isoleucine, pyrrolysine, selenocysteine.)
- `-` alignment-gap characters: removed.
- `*` inside a sequence: kept and scored with the matrix's `*` row. Often a translation artefact.
- Duplicate identifiers: both records are scored and both are listed.
- Records that look like nucleotides (only A, C, G, T, U, N, with at least two of A, C, G, T). These are still scored as protein, which is probably wrong for DNA.
- A query file with more than one sequence: only the first is used.

## Not done

- No E-values, bit scores, or alignment text; the request asked for "the best few" and their scores.
- The whole database is read into memory before scoring. Very large databases would need streaming.
- Single-threaded per query: each database entry is scored in turn with the Biopython aligner.
