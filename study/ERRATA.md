# Known faults in the study's own materials

Found by the agents and reviewers. The files are left as they were, because the experiments used them. Items 4 and 7 are built into the task sheets, and so into
the hidden tests; the others are not tested. Our results say whether programs and checks agree with the sheets as written. Any new experiment must use corrected copies.

1. **P10 has the biology wrong.** It looks for the enzyme's site on the forward strand only. That is right for sites that read the same on both strands, such as `GAATTC`. For others,
   such as BbvCI (`CCTCAGC`), an enzyme also cuts where the site is on the opposite strand. We confirmed with Biopython's `Restriction` that our reference misses these for BbvCI
   and AciI ([enzyme_strands.md](results/followup/enzyme_strands.md)). It also cannot describe enzymes that cut outside their site, such as BsaI, because the offset may not be larger than the site. Our cross-check used only enzymes with symmetrical sites, so it could not show this.
2. **`ß` is read as `SS` in Python.** `upper()` does this. The shared Python reader and `hidden/reference.py` both have the fault, so it affects any Python program whose allowed letters include S. The dotless
   `ı` becomes `I` in the same way.
3. **Whole numbers of 19 digits or more are refused**, though the sheets set no limit.
4. **P08 refuses genes whose length does not divide by three.** Many vertebrate mitochondrial genes end in an incomplete stop codon, so this is a poor rule for table 2.
5. **P07 allows a sample to be called `ambiguous` or `unassigned`**, which gives two rows with one name.
6. **FASTQ names.** The sheets say a read starts with `@` and a name. The reference accepts `@` alone.
7. **P03 gives a reference melting temperature** (25 nM of each strand, 50 mM sodium, no magnesium). It is not one to set a PCR machine by.
8. **An expert disagreed with ten of the rules in our sheets** ([EXPERT_SUMMARY.md](vague/EXPERT_SUMMARY.md)). The sheets refuse, or pass over in silence, odd but real data that a scientist would want handled and mentioned.
