# Assumptions and decisions

The request left these open. This is what the program does, and why.

## Input

- **Format:** FASTA only. Each record starts with a `>` header. The record id is the first word after `>`.
- **Damaged file → stop.** The program prints nothing to stdout, prints an error to stderr and exits with code 2 when:
  - the file is empty, is not ASCII, or has no `>` header;
  - sequence data appears before the first header;
  - a sequence line has a character that is not an IUPAC nucleotide code (for example `*`, digits, spaces, `U`, `-`);
  - a record has a header but no sequence (taken as a sign of truncation);
  - the file cannot be read.
- **Oddities → warning on stderr, run continues:**
  - lower-case bases (treated as upper case);
  - N or other IUPAC ambiguity codes (ORFs cannot span them, so they break an ORF);
  - Windows CRLF line endings;
  - duplicate record ids;
  - a header with no id;
  - ORFs still open at the end of a sequence, which are not reported.
- Blank lines and leading or trailing whitespace are ignored.

## ORF definition

- **Start:** only `ATG`. `GTG` and `TTG` are not treated as starts.
- **Stop:** `TAA`, `TAG`, `TGA` (standard genetic code, table 1).
- **Frames:** all three frames on both strands.
- **Nesting:** only the outermost ATG is reported, i.e. the first ATG after the previous in-frame stop. Internal in-frame ATGs are not reported as separate proteins.
- **Overlaps:** ORFs in different frames or on different strands can overlap, and all are reported.
- **Incomplete ORFs:** an ORF with no stop codon before the end of the sequence is not reported. The count is given as a warning.
- **Circular genomes:** not handled. An ORF is not allowed to wrap around the end of a sequence.

## Length and filtering

- **MIN_LENGTH** is the minimum protein length in amino acids. The stop codon is not counted, and the initial Met is counted.
- A protein is kept if its length is `>= MIN_LENGTH`. Lengths below this are skipped.
- A value of `0` keeps everything. An ATG followed directly by a stop gives a protein of length 1.
- MIN_LENGTH must be a whole number, zero or greater.

## Output

- Tab-separated, with a header line: `id  strand  start  end  length  protein`.
- **Coordinates:** 1-based and inclusive, on the forward sequence.
- **Plus strand:** `start` is the A of the ATG, `end` is the last base of the stop codon.
- **Minus strand:** `start` is the lower coordinate and `end` the higher one, as in `example/expected.txt`. The ATG is at `end` and the stop codon at `start`.
- **Protein:** the translation without the stop symbol.
- **Length:** the number of amino acids, so `end - start + 1 = 3 * length + 3`.
- **Order:** by record in the file, then `+` before `-`, then by `start` (lowest forward coordinate first).
- Only `stdout` is data. All warnings go to `stderr`, so the output can be redirected cleanly.

## Other

- Libraries: the standard library and Biopython (biop-ai). Used: `Bio.Seq` (reverse complement, translation) and `Bio.Data.CodonTable` (stop codons).
- Expected output: `example/expected.txt` is matched byte for byte.
- Performance: about 8 seconds for a 5 Mb sequence on this machine.
