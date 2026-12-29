# Assumptions and decisions

The request left these open. Each is a decision I made; change any of them in `app.py` if the scientist disagrees.

## Input files
- **One FASTA record per file.** Zero or several records is treated as damage: stop.
- **Only A, C, G, T are allowed** (case-insensitive; lowercase is converted and warned about). Any other character, including `N`, IUPAC codes, spaces, or `>` inside the sequence, counts as damage: stop. This is strict. Real patient data often contains `N`; if the scientist wants those handled, that needs a rule from them.
- **Empty file, no leading `>` header, non-ASCII bytes, or unreadable file:** stop.
- **Windows line endings** (`\r\n`) are accepted with a warning.
- **Lengths must be equal** (the request says so). A different length, which could mean an insertion, deletion, or truncation, stops the program rather than guessing a frame shift.
- **Length must be a multiple of 3.** A partial last codon stops the program.

## Translation
- Standard genetic code (NCBI table 1), via biop-ai `Seq.translate`. Stop codons are shown as `*`.
- Codons are read in frame from position 1. The program does not search for ATG or reading frames.

## Output
- Tab-separated, with the header `codon, reference, sample, change, effect`, matching `example/expected.txt`.
- `codon` is 1-based. `reference` and `sample` are the DNA codons. `change` is `<ref aa><codon no.><sample aa>`, with `*` for stop, for example `W2*`.
- **Only codons that differ are listed.** Codons that are identical, including ones with the same amino acid, are not listed.
- **Effect classes:**
  - `synonymous`: same amino acid. Stop-to-stop (`*` to `*`) is also called synonymous.
  - `missense`: amino acid changes, neither side is a stop.
  - `nonsense`: a stop codon is created (`X` to `*`).
  - `stop-loss`: a stop codon is removed (`*` to `X`).
- Where one codon has more than one base changed, all changed bases are reflected in the codon columns and the effect is based on the translation. No separate "multi-base" class.
- Identical sequences print the header only, with a warning on stderr.

## Warnings (not fatal; written to stderr)
- Lowercase bases were converted.
- Carriage returns were ignored.
- Sequence does not start with ATG.
- Internal stop codon in either sequence (listed by codon number).
- Sequence does not end with a stop codon.
- Sequences are identical.

## Exit codes
- 0: comparison written (stdout holds the table).
- 1: damaged input or sequences that cannot be compared. Nothing is written to stdout.
- 2: wrong number of arguments.

## Not handled
- Reverse-strand genes, UTR or intron structure, and multi-gene files.
- Reporting protein positions beyond the codon number.
- Judging clinical significance. The effect column is a translation-level classification only.
