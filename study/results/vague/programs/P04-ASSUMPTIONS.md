# Assumptions and decisions

The request left these open. Each one is my decision.

- **Score.** Each database sequence gets its raw Smith-Waterman local alignment score with BLOSUM62. No normalising, no E-value, no alignment printed. Only the score is used for ranking.
- **Gap cost.** The first gap letter costs 11, and each further gap letter costs 1. A gap of length n costs 11 + (n - 1). This is the open/extend convention of Biopython's PairwiseAligner.
- **Query.** The query file is read as FASTA. If it holds more than one sequence, only the first is used.
- **Ranking.** Highest score first. Ties keep the order the sequences appear in the database file.
- **TOP.** Must be a whole number of at least 1. If TOP is larger than the database, every sequence is listed.
- **Letters.** Case is ignored. Any letter not in the BLOSUM62 table (such as U, O, or '-') is replaced by X, the table's unknown-residue letter, before scoring. Nothing is rejected for this.
- **IDs.** The ID printed is the first word of each FASTA header, as Biopython reads it.
- **Output.** Tab-separated with a header line (`rank  id  score`), written to stdout. This matches example/expected.txt. Scores are whole numbers because BLOSUM62 is an integer matrix.
- **Errors.** Bad arguments, a bad TOP, or an unreadable or empty FASTA file print a message to stderr and exit with status 2.
- **Matrix file.** blosum62.txt is read from the program's own folder, so `./run` works from any directory.
