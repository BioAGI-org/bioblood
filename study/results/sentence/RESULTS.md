# Does one sentence help?

29 December 2026. Twenty new Claude Haiku 5.5 agents each wrote one Python program, ten from the pilot's requests (`plain`) and ten from the same requests plus: **"Stop if the file is damaged, and tell me about anything odd."** (`asked`). The [plan](../../vague/SENTENCE.md), tests, scorer and analysis were pushed first (commit `9a3d87e`).

**Yes, clearly, with this model and these tasks. The share of damaged-file tests that passed in silence fell from 43.0% to 2.4%** (−40.6 points, 95% interval −59.1 to −22.2, exact sign-flip p = 0.004). Nine tasks improved. The tenth, P03, had no silent tests in either arm.

**Correction, later the same day.** The sentence has a cost that this page first missed. On 26 valid but unusual files, listed after reviewers found the problem and so not a sample of real files, the `asked` programs gave no results for 12, and `plain` for 1 ([valid_files.md](valid_files.md)). So "no good file was refused" is true only of our 88 ordinary files. Other rules for the main measure are in [RECHECK.md](RECHECK.md). The [paper](../../paper/PAPER.md) has the full account.

| | `plain` | `asked` |
|---|---|---|
| Damaged-file tests silent | 37 of 82 | 2 of 82 |
| Damaged files refused, as the expert wanted | 35 of 82 | 69 of 82 |
| Odd but real inputs where the user was told | 6 of 15 | 14 of 15 |
| Good input: silent wrong answers | 1 of 88 | 0 of 88 |
| Good input: wrongly refused | 0 of 88 | 0 of 88 |
| Good input: right answer, with a message as well | 7 of 88 | 58 of 88 |

## What it cost

- **None of the 88 ordinary files was refused.** Of 26 valid but unusual ones, 12 were (see the correction above).
- **Many more messages.** Two thirds of right answers came with one. Some would help a user, such as an odd number of cysteines. Others are noise: P03 warns about primers outside 40 to 60% GC, P05 always prints the names of the two records, and P01 suspects the quality scale when every quality is high. A user may learn to ignore them. We did not test that.
- **One message is false.** P07 warns that reads within the limit of two barcodes "are counted as ambiguous". The program gives them to the closer barcode, which is right. We found this by hand. We did not check the truth of every message.
- **More work for the agents:** 0.45 million tokens against 0.30 million (corrected: an earlier count left some out), and longer programs.

## What was still missed

- **P08, a space inside a sequence.** It mentions a missing stop codon, but not the space.
- **P10, the same.** Its only message is about another record.
- **P02, two starts for one stop** (a probe). It reports the longer and does not say so.
- **Repeated names** were usually mentioned but not refused. The expert would refuse them.

## Read with care

- **The sentence names what we measure**, and someone who knew the tests wrote it. A gain was expected. The size of it, and that no ordinary file was refused, were not known.
- **P05 tests the wrong thing.** Its damaged files hold two records where the program wants one. The `asked` program refused five for that reason, not for the damage. Counting those as silent gives 43.0% and 7.9%, p = 0.016.
- **The hand verdicts matter somewhat** ([sentence_robust.py](../../vague/sentence_robust.py), not planned; [output](ROBUST.md)). The result stays clear if any message counts as telling the user (35.2% to 0.0%, p = 0.016), or if only stopping counts (48.6% to 14.9%, p = 0.031). It is not clear if we take the kinder rule for `plain` and the stricter for `asked` (35.2% to 14.9%, p = 0.125).
- **An AI model read the 86 results**, in random order and without the arm. The style of a message often gives the arm away.
- **The one silent error on good input** in `plain`, P01, counts N in percent GC. The program's notes say so. The expert would leave N out, but called that a guess.
- **The pilot agrees:** its ten programs, from the same requests as `plain`, were silent on 41.1% of the same tests. Those agents had seen some of the author's notes, and these had not, so the notes do not seem to have mattered much.
- One run in each cell, one model, ten small tasks, one expert who is an author.

## Tables

| Task | Damaged files silent: plain | Damaged files silent: asked | Damaged files refused: plain | Damaged files refused: asked | Odd data told: plain | Odd data told: asked | Good input silent: plain | Good input silent: asked | Good input refused: plain | Good input refused: asked | Right, with a message: plain | Right, with a message: asked |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P01 | 2 of 8 | 0 of 8 | 6 of 8 | 6 of 8 | 0 of 0 | 0 of 0 | 1 of 9 | 0 of 9 | 0 of 9 | 0 of 9 | 0 of 9 | 6 of 9 |
| P02 | 6 of 8 | 0 of 8 | 2 of 8 | 7 of 8 | 0 of 3 | 2 of 3 | 0 of 11 | 0 of 11 | 0 of 11 | 0 of 11 | 0 of 11 | 2 of 11 |
| P03 | 0 of 3 | 0 of 3 | 3 of 3 | 3 of 3 | 2 of 2 | 2 of 2 | 0 of 7 | 0 of 7 | 0 of 7 | 0 of 7 | 0 of 7 | 7 of 7 |
| P04 | 6 of 10 | 0 of 10 | 1 of 10 | 9 of 10 | 1 of 2 | 2 of 2 | 0 of 9 | 0 of 9 | 0 of 9 | 0 of 9 | 0 of 9 | 7 of 9 |
| P05 | 3 of 9 | 0 of 9 | 4 of 9 | 9 of 9 | 1 of 4 | 4 of 4 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 | 8 of 8 |
| P06 | 2 of 9 | 0 of 9 | 7 of 9 | 7 of 9 | 1 of 1 | 1 of 1 | 0 of 6 | 0 of 6 | 0 of 6 | 0 of 6 | 0 of 6 | 6 of 6 |
| P07 | 2 of 10 | 0 of 10 | 8 of 10 | 8 of 10 | 0 of 1 | 1 of 1 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 | 7 of 8 |
| P08 | 4 of 9 | 1 of 9 | 2 of 9 | 7 of 9 | 1 of 1 | 1 of 1 | 0 of 7 | 0 of 7 | 0 of 7 | 0 of 7 | 7 of 7 | 7 of 7 |
| P09 | 6 of 8 | 0 of 8 | 0 of 8 | 7 of 8 | 0 of 0 | 0 of 0 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 | 0 of 8 | 8 of 8 |
| P10 | 6 of 8 | 1 of 8 | 2 of 8 | 6 of 8 | 0 of 1 | 1 of 1 | 0 of 15 | 0 of 15 | 0 of 15 | 0 of 15 | 0 of 15 | 0 of 15 |
| **All** | 37 of 82 | 2 of 82 | 35 of 82 | 69 of 82 | 6 of 15 | 14 of 15 | 1 of 88 | 0 of 88 | 0 of 88 | 0 of 88 | 7 of 88 | 58 of 88 |

Damaged files silent, mean over tasks: plain 43.0%, asked 2.4%
Asked minus plain: -40.6 points (95% interval -59.1 to -22.2); exact sign-flip p = 0.004
Tasks with fewer silent: 9 more: 0 the same: 1

Verdicts: [verdicts.tsv](verdicts.tsv), for the numbered results in [sheet.md](sheet.md); [key.json](key.json) gives the program. Programs: [programs](programs). Tokens and time: [usage.tsv](usage.tsv).
