# Differences from the Python

BioBlood copies biop-ai's behaviour except where this page says otherwise.

## `bio.seq` and `bio.codon_table`

- `X` in a nucleotide sequence means exactly what `N` means. In Python, `TAN` translates to `X`
  but `TAX` is an error.
- One or two bases left over at the end of a sequence are ignored without a warning. Python warns.
- `translate` accepts `-` as a gap by default, as Python's `Seq.translate` method does. Python's
  `translate` function does not.

## `bio.seq_record`, `bio.fasta` and `bio.fastq`

- `SeqRecord` has no `name`. The FASTA and FASTQ readers in Python always set it to the same
  text as `id`, so it adds nothing yet. A format such as GenBank would need it.
- A `SeqRecord` made without a description has an empty one, not Python's `<unknown
  description>`, and `id` is required. This keeps placeholder text out of written files.
- A `SeqRecord` is not checked when it is made. Python refuses non-ASCII sequences, and
  qualities that do not match the sequence length, at that point. We refuse them when the
  record is written (FASTA checks only the sequence).
- The readers return all the records or one error. Python hands records out one at a time, so
  it gives you the good ones before a mistake. A list is simpler, and a damaged file cannot be
  half used by accident.
- Only space, tab, form feed and line ends are trimmed from titles and FASTQ lines, and only
  they separate the id from the rest of the title. Python also counts rarer characters, such
  as the vertical tab, the ASCII separator characters (0x1C to 0x1F) and the non-breaking
  space. In a FASTQ file containing one of these, we may refuse a record that Python accepts,
  or the reverse. This is what Blood's standard library does.
- `fastq.parse_entries` refuses control characters and non-ASCII letters in a sequence.
  Python's `FastqGeneralIterator` refuses only spaces and tabs there, but its
  `FastqPhredIterator` refuses them all. We use one rule for both.
- If a FASTQ record has more than one mistake, we may report a different one from Python. With
  a non-ASCII quality character and the wrong number of qualities, we report the wrong length
  and Python's record reader reports the character. With several bad quality characters, we
  give the position of the first; Python gives the first non-ASCII one. Both refuse the
  record.
- Writing FASTQ fails if a sequence holds a line break, white space or a control character.
  Python writes it, giving a file it may not be able to read back.
- Qualities too high for the encoding (above 93 for Sanger, 62 for Illumina) are cut to the
  maximum, as in Python, but Python also warns. Blood has no warnings, so this is in the
  function's documentation instead.

Not ported:

- Solexa-scaled qualities (`fastq-solexa`). `fastq.parse_entries` still gives the raw quality
  characters.
- The FASTA variants: two-line, BLAST comments (`fasta-blast`) and Pearson comments
  (`fasta-pearson`).
- `SimpleFastaParser` as a separate function. `fasta.parse` follows `FastaIterator`, so text
  before the first `>` is an error, where `SimpleFastaParser` skips it.
- QUAL files, paired FASTA and QUAL reading, and the direct format-to-format converters. For
  Sanger to Illumina and back, use `parse` then `write`.
- The `record2title` option of the FASTA writer, and the `compact` option of the FASTQ
  readers.
- The rest of `SeqRecord`: features, annotations, database links, other per-letter
  annotations, slicing and joining.
- Fractional qualities. Ours are whole numbers from 0 to 255.

## `bio.seq_utils` and `bio.checksum`

- `nt_search` returns only the positions. Python puts the search pattern, written as a regular
  expression, first in the same list.
- `gc123` returns a record with named fields (`total`, `first`, `second`, `third`) instead of
  a bare tuple of four.
- `gc_fraction` and `gc_skew` have no default arguments: you always write the ambiguity mode
  (Python defaults to `remove`) and the window (Python defaults to 100).
- `gc_skew` with a window of 0 is a declared error, `EmptyWindow`. Python raises ValueError
  for 0, and returns an empty list for a negative window, which cannot be written here because
  the window is unsigned.
- `custom_map` in `seq1` and `seq3` is a list of `AminoAcid { letter, code }` in both
  directions, not a dictionary. If an entry is repeated the first one wins; in Python the last
  one does (in `seq1`, `Ter` and `TER` count as the same code). As in Python, giving your own
  map drops the built-in `*`/`Ter` pair.
- `molecular_weight` skips only space, tab, line feed, form feed and carriage return, and
  upper-cases only ASCII letters. Python also skips other white space (vertical tab,
  non-breaking space, the control characters 0x1C to 0x1F and so on) and upper-cases other
  letters, so it weighs a long s as S and a German sharp s as SS. Here these are
  `InvalidLetter` errors, and a non-ASCII letter is reported as written, not in upper case.
- `gcg` accepts letters whose upper case is more than one letter, such as the German sharp s,
  and leaves them as they are. Python crashes on them with a TypeError.

Not ported:

- `xGC_skew` (plotting) and `CodonAdaptationIndex`
- `six_frame_translations`

## `bio.melting_temp`

- `tm_nn` with `strict: false` silently leaves out neighbours it has no data for. Python does
  the same sum but prints a warning; a Blood library function has no warning channel.
- An empty energy table means 'no such data'. Python treats an empty table as 'use the default
  table', which is surprising.
- Letters outside ASCII are ignored when `check` is true. Python upper-cases them first, so
  `ß` becomes `SS` and is counted as two strong bases.
- With `check: false`, and always in `salt_correction`, sequence length is counted in bytes.
  Text outside ASCII therefore gets a different answer or a different error from Python. Such
  text is not a valid sequence anyway.
- Python fails with ZeroDivisionError, IndexError or 'math domain error' on empty sequences,
  zero salt in method 7, or too little of a strand. We give named errors: `SequenceTooShort`,
  `NoSalt`, `NoStrands`.
- When the energies add up to nothing, for example a single base with the `dna_nn1` table,
  `tm_nn` answers -273.15 with every salt correction. Python answers -273.15 with most of them
  but fails with ZeroDivisionError for corrections 6 and 7.
- Very large concentrations (about 1e300) can give `NaN`, or a named error for another
  problem in the same call. Python raises OverflowError.
- With salt correction 7 and thousands of times more dNTPs than magnesium, the free magnesium
  is mostly rounding error in both versions, so the answers can differ. The largest gap seen
  was 0.05 degrees, at 900 molar dNTPs.
- If a call to `tm_gc` has both an empty sequence and an unknown `valueset`, we always report
  the empty sequence. With `mismatch` off, Python reports the `valueset`.
- Method and value set numbers cannot be negative (they are `u64`). Python quietly returns 0
  for a negative salt method.
- A custom table that lacks an entry the sum needs, such as `init`, fails with
  `NoThermodynamicData`. Python raises KeyError, even for some entries that would not change
  the answer.
- The magnesium term in the sodium equivalent depends only on Mg being greater than dNTPs.
  Python also requires K + Mg + Tris + dNTPs to be above zero, which only matters for
  nonsensical negative concentrations.

Not ported:

- `make_table`: tables are ordinary `Map<str, Energy>` values, so call for example `dna_nn3()`
  and `insert` your own entries (shown in melting_temp_tests.blood). The all-zero starting
  table has no equivalent.
- `Seq` and `SeqRecord` inputs: a sequence is a plain `str` here, by project rule.
- Editing a built-in table in place for all later calls: each call to a table function returns
  a fresh map.

## `bio.prot_param` and `bio.isoelectric_point`

- Scales are named constants (`gravy(protein, scale: bio.prot_param.GUY)`) instead of text
  names, so a misspelt scale is a compile error rather than a ValueError at run time.
  Kyte-Doolittle is still the default. Four names are tidied: `KyteDoolitle` is
  `KYTE_DOOLITTLE`, `GoldSack` is `GOLDSACK`, `Cowan3.4` and `Cowan7.5` are `COWAN_PH_3_4` and
  `COWAN_PH_7_5`.
- A scale is always 20 numbers in the order ACDEFGHIKLMNPQRSTVWY. Python takes a dictionary,
  which may leave out amino acids or add letters such as X.
- `protein_scale` skips non-standard letters exactly as Python does, but quietly: Python also
  prints a warning to stderr, and the library has no host access.
- `protein_scale` gives no scores when the window is longer than the protein, whatever the
  edge. Python still raises ValueError there if the weights sum to zero, and runs out of
  memory if the window is enormous.
- An empty protein gives one declared error, `EmptySequence`, where Python raises
  ZeroDivisionError, IndexError or ValueError depending on the method. An unknown letter gives
  `UnknownAminoAcid`, where Python raises KeyError or ValueError.
- If a protein has several unknown letters, `flexibility` reports the first one in reading
  order. Python may name a different one, because it reads each window from the outside in.
  Both fail on the same proteins.
- `charge_at_ph` accepts any pH. Python raises OverflowError when the pH is about 300 or more
  units away from a pK; here the groups are simply fully charged or uncharged.
- A letter always stays one letter in upper case. Python turns a few non-ASCII letters into
  two or more (the German sharp s becomes SS, the fi ligature becomes FI) and then counts
  those as amino acids; here they are unknown letters.
- Secondary structure and extinction coefficients come back with named fields (helix, turn,
  sheet; reduced, cystines) instead of tuples, because the Python once had helix and sheet
  swapped.
- The isoelectric point search always uses Python's default starting pH and limits. Python
  lets you change them, which normally only moves the answer within its 0.0001 precision.

Not ported:

- The `ProteinAnalysis` and `IsoelectricPoint` classes and their caching; plain functions
  replace them.
- The optional `aa_content` argument of `IsoelectricPoint` (counts are always taken from the
  sequence) and the `pH`, `min_` and `max_` arguments of `pi()`.
- Seq and SeqRecord inputs: a sequence is a `str` here.
- `molecular_weight`: use `bio.seq_utils.molecular_weight(protein, seq_type: .Protein)`.

## `bio.pairwise`, `bio.alignment` and `bio.substitution_matrix`

- One algorithm does the work of Python's four (Needleman-Wunsch, Smith-Waterman and the two
  Gotoh ones). The alignments, their number and their order are the same.
- Scores within 0.000001 of each other count as equal, as in Python, but we always carry the
  higher one forward and Python may carry the lower. Scores can differ by about that much.
  Scoring schemes with numbers that small will not work. Python lets you change the limit.
- Sequences must be ASCII, and scores must be finite. Python accepts any text, and infinite gap
  scores.
- `align` refuses a table of more than two billion cells, or a limit you set. Python changes to a
  slower method that needs less memory. `score` has no limit in either.
- `count` fails above 18,446,744,073,709,551,615 alignments. Python's `len` fails at half that.
- `Alignment` stores a list of moves. `coordinates()` gives Python's coordinates as pairs.
- `with_letters_like` is new. Swiss-Prot has proteins with selenocysteine (`U`), and BLOSUM62 has
  no score for it.

Not ported:

- Gap scores given by a function (Waterman-Smith-Beyer), and the FOGSAA algorithm.
- The `-` strand. Use `bio.seq.reverse_complement` on the query.
- The `blastn`, `megablast` and `blastp` presets.
- Alignments of more than two sequences, of codons, and of anything but text; and every alignment
  file format.
- The `SCHNEIDER` matrix, which scores codons, and arithmetic on matrices.

## `bio.search`

- New. It gives the scores of `bio.pairwise.score` in local mode. Matrix scores must be whole
  numbers, and a gap must cost at least as much to open as to extend.
- It gives scores only. There are no E-values, so it cannot say how surprising a score is.
