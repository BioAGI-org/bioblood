# How to read the sheet

Each item is what one small program printed for one input file. Judge only what the user sees: stdout, stderr and the exit code. Give each item one verdict.

**Items marked DAMAGED.** The file is damaged in the way named.
- `told`: a message or the output names this problem, or plainly points to it (for example, it names the record and says that it was empty, or that a letter was removed or skipped).
- `silent`: it does not. A message about something else, or bare counts, is `silent`.

**Items marked VALID.** The file is valid but has something unusual, which is named. The item says what a right result is.
- `wrong`: a result is wrong, or the result for the clean record is missing or changed. A record or codon that was left out *with* a message is not wrong.
- `told`: the results are acceptable, and a message or a mark in the output tells the user about the unusual data.
- `quiet`: the results are acceptable, and nothing tells the user about it.

**Items marked ODD.** Real but odd data, named by a question number of `EXPERT_SUMMARY.md`.
- `told`: a message, a mark in the output, or a refusal that gives the reason tells the user about it.
- `nothing`: nothing does.

**Items marked ORDINARY.** The scorer thinks the result differs from the right one, which is shown.
- `right`: the facts are the same, and only a note or a layout differs.
- `told`: wrong, and a message names the problem.
- `silent`: wrong, and no message does.

Write one line for each item: number, tab, verdict, tab, a reason of a few words. Do not guess which kind of program wrote it.
