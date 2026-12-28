# Experiment B: writing down what must be true

28 December 2026. Twenty Claude Haiku agents each wrote checks for one correct program, from the same six properties for both
languages. We then ran those checks against the 433 mistakes that had been silent in experiment A. Question, method and
criteria: [PROTOCOL.md](../../PROTOCOL.md) version 3, committed before any agent started.

**Written checks caught nearly all the mistakes that both languages had missed. Silent wrong answers fell from 42% to 6% of
planted mistakes in Python, and from 39% to 2% in Blood.**

**By the planned measure Blood did better: 96% caught against 88%, a difference of 8.5 points (95% interval 0.7 to 20.3). We do
not think the language is the reason.** See "Why the difference" below.

**Almost nothing was formally verified.** Of 120 claims, one was a proof for every input. It was in Python.

### Silent mistakes caught

| Program | Python | Blood |
| --- | --- | --- |
| P01 | 27 of 27 | 19 of 20 |
| P02 | 25 of 25 | 28 of 28 |
| P03 | 13 of 31 | 25 of 26 |
| P04 | 14 of 15 | 16 of 17 |
| P05 | 18 of 19 | 21 of 21 |
| P06 | 20 of 20 | 22 of 22 |
| P07 | 14 of 19 | 16 of 19 |
| P08 | 22 of 23 | 16 of 16 |
| P09 | 12 of 12 | 10 of 10 |
| P10 | 28 of 36 | 25 of 27 |
| **Mean of the ten** | **88%** | **96%** |
| 95% interval | 75% to 97% | 93% to 99% |

Blood minus Python: 8.5 points, 95% interval 0.7 to 20.3.

### Of every mistake planted in these ten programs, how many are still silent

|  | Python | Blood |
| --- | --- | --- |
| After the language's own checks | 227 of 543 (42%) | 206 of 528 (39%) |
| After the written checks as well | 34 of 543 (6%) | 8 of 528 (2%) |

### Level claimed for each of the 60 properties

| Level | Python | Blood |
| --- | --- | --- |
| `all` | 1 | 0 |
| `bounded` | 44 | 44 |
| `samples` | 15 | 15 |
| `running` | 0 | 1 |
| `none` | 0 | 0 |

### By kind of mistake, all programs together

| Mistake | Python | Blood |
| --- | --- | --- |
| comparison | 37 of 40 | 39 of 39 |
| arithmetic | 42 of 50 | 37 of 37 |
| number | 51 of 55 | 56 of 58 |
| and-or | 5 of 10 | 5 of 9 |
| missing not | 4 of 5 | 3 of 4 |
| missing line | 24 of 34 | 27 of 28 |
| swapped arguments | 15 of 16 | 16 of 16 |
| wrong name | 15 of 17 | 15 of 15 |

None of the checks raised a false alarm in 60 runs on the correct programs. No mistake was left out.

## Why the difference

This part was not planned. We looked because one program, P03, accounted for most of the gap: 13 of 31 in Python, 25 of 26 in Blood.

- The P03 Blood agent also compared the program's output with the example it had been given. That caught 12 of its 25 mistakes.
  The P03 Python agent checked only the six properties, and said it knew that a wrong number in the formula would get past them.
- This was a choice by one agent. Either language could do it in a line or two.
- We then added the example comparison to every run (`verification/with_example.py`). Python rose to 95% and Blood to 97%. The
  difference is 1.7 points (95% interval -0.6 to 4.3), so no clear difference is left.
- Leaving out P03 alone gives 3.4 points (-0.1 to 7.3).

## What was missed

Most of the mistakes that got through do not break any of the six properties: they let bad input in. An example is
accepting two query sequences where one is allowed. The checks can only be as complete as the list of properties.

## Proof

- **What a tool proved for every input:** one property, P03 V1, by CrossHair in Python. It covers only 16 possible inputs, so
  checking them all is as good.
- CrossHair did not manage a proof where the code loops over text or lists. Several agents tried.
- No Blood agent reached a proof. Blood proves only ranges of numbers, and no agent managed to use that here. One tried, and was
  refused because it works only on numbers that cannot be negative.
- No Blood agent used `verify.explore`, the tool that reports `Proved`. They used plain loops over small inputs, which
  give the same assurance. Two said they avoided it so as not to overclaim.
- What did the work in both languages was old-fashioned: every small input, random larger ones, and a second simple version of the
  program to compare with.

## Claims

We read all 120, and looked at the code behind the doubtful ones. One is wrong: P08 Blood V4 says `bounded`, but it
cut a sequence into two lines, not two records as the property says. Several `bounded` claims cover every input of a small size but
only some of the possible letters or numbers. They say so.

## Effort

| Mean for each run | Python | Blood |
|---|---|---|
| Tokens | 78,291 | 93,337 |
| Tool calls | 13 | 18 |
| Seconds | 432 | 353 |

About 1.7 million tokens in all. Agents ran side by side, so times are rough.

## Audit

No agent's commands mention the hidden tests, the list of mistakes, the protocol or another run's folder. About half wrote a scratch
file outside their folder, against the rules, and mostly deleted it. The harness flagged one report (P03 Blood) for review. We read
every command that agent ran and found only that. All 20 left the insides of the functions unchanged.

## Limits

One agent for each program and language. The agents knew that mistakes would be planted, and many tested their checks that way. The
author of the programs also wrote the properties. Ten programs is few, and the result by the planned measure leans on one of them.

## Files

`checks.jsonl` has every run, `runs/` has what each agent wrote, `usage.tsv` has the effort, and `with_example.txt` the check added
afterwards.
