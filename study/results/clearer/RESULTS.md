# Does a clearer sentence stop the refusals?

29 December 2026. Twenty new Claude Haiku 5.5 agents wrote the ten programs again. Half the requests had the sentence of experiment E (`asked`), and half a clearer one: **"Stop if the file is damaged. Unusual but valid data is not damage: carry on, and tell me about it."** (`clearer`). The [plan](../../vague/CLEARER.md), files, scorer and analysis were pushed first (commit `441eb31`).

**Promising, but not shown. Refusals of valid but unusual files fell from 10 of 30 to 2 of 30, but in only four tasks, so by our rule the result is not clear** (−26.7 points, 95% interval −56.0 to 2.6, exact sign-flip p = 0.125). No task got worse. The silence about damaged files did not come back.

| | `asked` | `clearer` |
|---|---|---|
| **Valid but unusual, 30 files** | | |
| No results | 10 | 2 |
| Wrong result | 0 | 3 |
| Acceptable, nothing said | 0 | 3 |
| Acceptable, and the user told | 20 | 22 |
| **Damaged, 80 files** | | |
| Silent | 3 | 4 |
| Told, but not stopped | 9 | 17 |
| Refused | 68 | 59 |
| **Odd but real, 15 inputs** | | |
| Told, with results | 11 | 12 |
| Refused, with the reason | 2 | 1 |
| Nothing said | 2 | 2 |
| **Ordinary, 88 files** | | |
| Refused | 0 | 0 |
| Wrong, nothing said | 1 | 0 |
| Wrong, with a message | 1 | 0 |
| Right, with a message as well | 66 | 53 |

## What we make of it

- **The guard was met.** Damaged files silent: 3.7% and 5.4%, averaged over tasks (+1.7 points, −4.8 to 8.2). Our limits were 10% and 10 points. The interval allows a rise of 8 points.
- **Experiment E repeats.** The old sentence again left little silence: 3.7%, against 2.4% in E.
- **Fewer refusals are not the same as better answers.** Of the eight refusals that went away, two became wrong results. The files handled as we would want, with the user told, rose only from 20 to 22.
- **The three wrong results.** For RNA reads, P01 gave a GC content of 66.7% where 50% is right; its note mentions "ambiguity codes" but not that the GC is affected. For two degenerate primers, P03 marked the melting temperature as NA and said so, but counted the ambiguous bases as not G or C without a word. The last two can be argued. P01 with the old sentence treated an ambiguous base in the same way and was counted as `told`, because the right answer that we wrote for that file was looser. By one standard the count is 0 against 1, or 1 against 3.
- **The two refusals that remain** are FASTQ reads over several lines. Both sentences failed on these, in both tasks. The programs read the file themselves, and took the layout for damage.
- **Damaged files were stopped less often** with the clearer sentence. It processed 21 of 80, against 12, nearly all with a message. *Not planned, and found by a reviewer:* 27.0% against 14.0% averaged over tasks (+13.0 points, 2.9 to 23.1), p = 0.031, six tasks worse and none better ([STOPPED.md](STOPPED.md)). So this cost is clearer than the benefit.

## Read with care

- **Only six tasks had a refusal to remove**, so a clear result needed all six to improve. Four did. Chance in how an agent writes one program is large: P06 refused all three of its files with the old sentence in E, and none here. The test was too small to be sure of an effect of this size.
- *Not planned:* if we average the two sets of programs with the old sentence, from E and from here, on these 30 files, they refuse 42%, against 6.7%, with seven tasks better and none worse (p = 0.016). We knew the figure for E's programs when we wrote the plan, and they ran at another time, so this is a hint and not a test.
- **Two new agents read the 113 unclear results** separately, without the arm. They gave the same verdict on every one. They are the same model with the same instructions, so this shows that the instructions are clear, not that the verdicts are right. They noted that a softer reader would call both primers `told`.
- One model, one run in each cell, small files made by hand.
- **Tokens:** 0.43 million in each arm, not counting text read again from the cache. The figures for E are now counted in the same way ([usage.py](../../vague/usage.py)): 0.45 million with the sentence and 0.30 without. The earlier 0.31 and 0.23 left some out.

Verdicts: [verdicts.tsv](verdicts.tsv), the same as [verdicts_a.tsv](verdicts_a.tsv); second reader [verdicts_b.tsv](verdicts_b.tsv); for the numbered results in [sheet.md](sheet.md). [key.json](key.json) gives the program. [Programs](programs), [order of starts](order.txt), [usage](usage.tsv).

All tables: [TABLES.md](TABLES.md).
