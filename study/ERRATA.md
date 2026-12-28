# Known faults in the study's own materials

Found by the agents and reviewers. The files are left as they were, because the experiments used them. None of the hidden tests covers these cases, so
no reported result changes. Any new experiment must use corrected copies.

1. **P10 has the biology wrong.** It looks for the enzyme's site on the forward strand only. That is right for sites that read the same on both strands, such as `GAATTC`. For others,
   such as BsaI (`GGTCTC`), an enzyme also cuts where the site is on the opposite strand. We confirmed with Biopython's `Restriction` that our reference misses these for BsaI, BbvCI
   and AciI. Our cross-check used only enzymes with symmetrical sites, so it could not show this.
2. **`ß` is read as `SS` in Python.** `upper()` does this. The shared Python reader and `hidden/reference.py` both have the fault, so it affects any Python program whose allowed letters include S. The dotless
   `ı` becomes `I` in the same way.
3. **Whole numbers of 19 digits or more are refused**, though the sheets set no limit.
4. **P08 refuses genes whose length does not divide by three.** Many vertebrate mitochondrial genes end in an incomplete stop codon, so this is a poor rule for table 2.
5. **P07 allows a sample to be called `ambiguous` or `unassigned`**, which gives two rows with one name.
6. **FASTQ names.** The sheets say a read starts with `@` and a name. The reference accepts `@` alone.
7. **P03 gives a reference melting temperature** (25 nM of each strand, 50 mM sodium, no magnesium). It is not one to set a PCR machine by.
