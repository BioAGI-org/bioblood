# Experiment B2: the same job without the list

28 December 2026. Twenty new Claude Haiku agents had the same job as in experiment B, but no list of properties. They were asked for checks
"that the program is correct". Question, method and criteria: [PROTOCOL.md](../../PROTOCOL.md) version 4, committed before any of them ran.

**Agents without the list caught more: 98.9% of the silent mistakes, against 92.0% with it. The difference is -6.9 points (95% interval
-14.5 to -0.6). The protocol said that a result like this means the list does harm, and that the paper must say so.**

> **Added after review.** We no longer rely on "the list does harm". Resampling gives intervals that are too narrow with ten programs. A *t* interval is
> -15.3 to 1.5, and a sign-flip test gives p = 0.12 ([robust.md](../followup/robust.md)). Also, the worked example alone catches 76% of these mistakes
> ([example_only.md](../followup/example_only.md)). At least 12 of the 20 agents with the list also wrote a reference version, so that does not explain the difference.

**Without the list, 3 of 433 silent mistakes got through.** That is 2 of the 543 mistakes planted in Python, and 1 of 528 in Blood.

### Main measure

| Program | Python, with list | Python, without | Blood, with list | Blood, without |
| --- | --- | --- | --- | --- |
| P01 | 27 of 27 | 27 of 27 | 19 of 20 | 20 of 20 |
| P02 | 25 of 25 | 25 of 25 | 28 of 28 | 28 of 28 |
| P03 | 13 of 31 | 31 of 31 | 25 of 26 | 26 of 26 |
| P04 | 14 of 15 | 15 of 15 | 16 of 17 | 16 of 17 |
| P05 | 18 of 19 | 19 of 19 | 21 of 21 | 21 of 21 |
| P06 | 20 of 20 | 20 of 20 | 22 of 22 | 22 of 22 |
| P07 | 14 of 19 | 19 of 19 | 16 of 19 | 19 of 19 |
| P08 | 22 of 23 | 23 of 23 | 16 of 16 | 16 of 16 |
| P09 | 12 of 12 | 10 of 12 | 10 of 10 | 10 of 10 |
| P10 | 28 of 36 | 36 of 36 | 25 of 27 | 27 of 27 |
| **Mean** | **88%** | **98%** | **96%** | **99%** |
| All together | 193 of 227 | 225 of 227 | 198 of 206 | 205 of 206 |

- Both languages: 92.0% with the list, 98.9% without. Difference -6.9 points, 95% interval -14.5 to -0.6.
- Python only: 87.7% with the list, 98.3% without. Difference -10.6 points, 95% interval -24.2 to 0.2.
- Blood only: 96.2% with the list, 99.4% without. Difference -3.2 points, 95% interval -6.6 to -0.5.
- Without the list, Blood minus Python: 1.1 points, -1.8 to 5.0.

### Second measure: every run also compares with the example

| Program | Python, with list | Python, without | Blood, with list | Blood, without |
| --- | --- | --- | --- | --- |
| P01 | 27 of 27 | 27 of 27 | 19 of 20 | 20 of 20 |
| P02 | 25 of 25 | 25 of 25 | 28 of 28 | 28 of 28 |
| P03 | 30 of 31 | 31 of 31 | 25 of 26 | 26 of 26 |
| P04 | 14 of 15 | 15 of 15 | 16 of 17 | 16 of 17 |
| P05 | 18 of 19 | 19 of 19 | 21 of 21 | 21 of 21 |
| P06 | 20 of 20 | 20 of 20 | 22 of 22 | 22 of 22 |
| P07 | 14 of 19 | 19 of 19 | 16 of 19 | 19 of 19 |
| P08 | 22 of 23 | 23 of 23 | 16 of 16 | 16 of 16 |
| P09 | 12 of 12 | 10 of 12 | 10 of 10 | 10 of 10 |
| P10 | 34 of 36 | 36 of 36 | 26 of 27 | 27 of 27 |
| **Mean** | **95%** | **98%** | **97%** | **99%** |
| All together | 216 of 227 | 225 of 227 | 199 of 206 | 205 of 206 |

- Both languages: 95.7% with the list, 98.9% without. Difference -3.2 points, 95% interval -7.9 to 0.7.
- Python only: 94.9% with the list, 98.3% without. Difference -3.5 points, 95% interval -9.9 to 2.5.
- Blood only: 96.6% with the list, 99.4% without. Difference -2.8 points, 95% interval -6.1 to -0.5.
- Without the list, Blood minus Python: 1.1 points, -1.8 to 5.0.

### Missed without the list

- P04 Blood, line 36, number: `1` to `0`
- P09 Python, line 27, number: `60` to `59`
- P09 Python, line 27, number: `60` to `61`

Outcomes on the correct programs: {'quiet': 60}

There were no false alarms, and no mistake was left out.

## What it means

These points are our reading after seeing the results.

- **A list seems to narrow the job.** Agents with it checked the six properties, and some stopped there. The P03 Python agent of experiment B
  noticed that a wrong number in the formula would get past its checks, and left it because it was outside the list.
- **Agents without it built a second version.** All 20 compared the program with their own reference, written from the task sheet, usually on every small
  input and then on random ones. Nineteen also used the supplied example.
- **The task sheet was the real list.** It has numbered requirements, formulas and tables. So this does not show that saying what must be true is
  useless. It shows that six properties added nothing to a good task sheet, and may have distracted from it.
- **With the example added to every run, the second measure, the difference is no longer clear:** -3.2 points (-7.9 to 0.7).
- **The languages were alike again:** Blood minus Python is 1.1 points (-1.8 to 5.0).

## Mistakes the agents found in our own programs

We had called the programs correct, because they pass all 274 hidden tests. Agents found two faults anyway.

- **A silent wrong answer in Python.** Python's `upper()` turns `ß` into `SS`, so a protein file with `ß` in it is accepted and measured as two serines. The
  task sheet says to refuse it. We confirmed it. The Blood program refuses the file. The P04 and P09 Python agents found this.
- **Very long whole numbers are refused** (19 digits or more) in both languages, though the task sheets set no limit. Several agents noticed.

Both are left as they are, so that the programs match the experiments. The hidden tests cover neither, so no result changes.

## Claims

The agents made 192 claims: 15 `all`, 68 `bounded`, 90 `samples`, 6 `running` and 13 `none`. Of the 15 `all`, 12 say only that the types are consistent. Two are
CrossHair proofs about small Python functions, and one compares two tables of constants, which would be better called `bounded`.

## Effort

| Mean for each run | Python | Blood |
|---|---|---|
| Tokens | 77,846 | 91,407 |
| Seconds | 377 | 308 |

About 1.7 million tokens in all, the same as with the list.

## Audit

No agent's commands mention the hidden tests, the list of mistakes, the protocol, the properties or another run. Several wrote scratch files outside their folder,
against the rules. All left the insides of the functions unchanged.

## Limits

One agent for each program and language, and one model. The two sets of agents ran at different times. The task sheets are unusually complete. With a vague
task, a list of properties might help. We have not tested that.
