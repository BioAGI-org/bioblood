# Assumptions

The request left these points open. Decisions made:

- **Input format.** `primers.tsv` has one primer per line, with no header: `name`, a tab, then the sequence. This matches the example. Blank lines are skipped. Windows line endings are accepted.
- **Sequence letters.** Lower case is converted to upper case. Any character other than A, C, G, T stops the run with an error that names the line and the bad letters (no ambiguity codes such as N are accepted).
- **Malformed lines.** A line without exactly two tab-separated columns, or an empty sequence, stops the run with an error naming the line. No partial output is printed.
- **Output.** A tab-separated table goes to stdout, with the header `name length gc_percent self_complementary tm`. Percentages and temperatures have two decimals, as in the example.
- **GC content.** Count of G and C divided by the length, times 100.
- **Self-complementary.** A primer is marked `yes` when its sequence equals its own reverse complement. Such primers use the self-complementary correction in Biopython (`selfcomp=True`, which uses the full 25 nM instead of half of it).
- **Melting temperature.** Biopython `Tm_NN` with the Allawi and SantaLucia 1997 nearest-neighbour table (`DNA_NN3`), 25 nM of each strand (`dnac1=25`, `dnac2=25`), 50 mM sodium (`Na=50`), and the default salt correction (`saltcorr=5`). No Mg, Tris, K or dNTP correction.
- **Very short primers.** A warning goes to stderr for primers under 10 bases. The melting temperature of such short sequences is not reliable (a 4-base test gave -54.54 C), and the number is still printed.
- **Errors.** Errors go to stderr and the exit code is 1 (2 for wrong usage).
