# Experiment F: does a clearer sentence stop the refusals?

**Status: done on 29 December 2026. See [the results](../results/clearer/RESULTS.md).**

*Plan, 29 December 2026. Dan agreed to the test before it was written up. Pushed before any agent ran.*

## Why

In [experiment E](../results/sentence/RESULTS.md) one sentence removed most of the silence about damaged files. But the programs then refused 12 of 26 valid but unusual files, against 1 of 26 without the sentence. The sentence does not say that unusual data is not damage. Does saying so help, and does it bring the silence back?

## What is compared

| Arm | The request of the pilot, plus |
|---|---|
| `asked` | "Stop if the file is damaged, and tell me about anything odd." (as in E) |
| `clearer` | "Stop if the file is damaged. Unusual but valid data is not damage: carry on, and tell me about it." |

The new sentence names no example, so that no file below is one that it mentions. The draft paper suggested one with examples; this replaces it.

Ten tasks, one new Claude Haiku 5.5 agent for each task and arm: 20 agents, about 0.65 million tokens. No run of E is reused, so `asked` is also a repeat of E. Sessions are clean, as in E ([run_agent.sh](run_agent.sh)); random order, ten at a time, both arms mixed.

## Files

- **Valid but unusual, 30 files, three for each task** ([clearer.py](clearer.py)). Last time we chose the files after refusals had been seen, and some could be argued with. This time there is an outside rule: every sequence letter is in the table of accepted codes in [NCBI's description of FASTA input](https://blast.ncbi.nlm.nih.gov/doc/blast-topics/), and the only unusual layout is a FASTQ read over several lines, which the format allows. Blank lines, gaps and dots are out, because NCBI forbids or doubts them. So are genes whose length does not divide by three, on which the expert and our errata disagree. Each file also has a clean record, or in P05 clean codons.
- **Damaged, 80 files**: those of E, except that in P05 the damage is now in the only record. In E those files held two records, and so tested the wrong thing. Two of its nine tests made no sense with one record, and the letter count test stays.
- **Ordinary, 88 files**, and the **15 odd inputs** on which the expert spoke: those of E.

## Measures

**Main: the share of the valid but unusual files that give no results**, `clearer` minus `asked`. "No results" means that the program ends with an error and prints nothing, or no more than one line. One difference for each task; exact two-sided sign-flip test and 95% *t* interval. Clear means p below 0.05, which needs at least six tasks to change in the same direction and none in the other.

**Guard: the share of damaged files that end `silent`**, by the same comparison. We call the clearer sentence safe enough if its mean share is at most 10%, and at most 10 points above `asked`. The interval is given with it.

**Described, not tested:**

- valid files with a *wrong* result, a result with the user *told* about the unusual data, and a result with nothing said (*quiet*). A sentence that turns refusals into wrong answers would be worse, not better;
- damaged files refused; the 15 odd inputs: told, refused, or nothing; ordinary files wrong, refused, or right with a message as well;
- whether `asked` repeats the 2.4% silent of E; tokens.

## What each result would mean

- **Main clear and guard met:** we recommend the clearer sentence, for this model and these tasks, unless it gives more wrong results on valid files than it saves refusals.
- **Main clear, guard failed:** a trade. We give both and recommend neither.
- **Main not clear:** not shown to help. `asked` refused files in only seven tasks in E, so the test can miss a real but modest effect. We would say so, and not that the sentence does nothing.

## Reading by hand

`clearer.py sheet` puts all results that need judgement on one sheet in random order, without the arm. Two new agents read it separately, with the instructions in [READING.md](READING.md), and are not told what we hope for. The author, an AI model, settles their disagreements before the key is opened. We report how often they agreed. In E the author read alone.

## Limits known now

- One model, one run in each cell, ten small tasks, small files made by hand. The same author wrote the sentence and chose the files, within the rule above.
- The style of a message can give the arm away.
- The scripts were tried on the programs of E, to find faults in the scripts, after the list of files was fixed. The list was not changed after that. On those programs, the ones written with the old sentence gave no results for 15 of the 30 files, in seven tasks, and the ones written without a sentence for 3, all primers.
