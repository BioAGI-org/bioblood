# Experiment A: planted mistakes

28 December 2026. 1,226 mistakes, planted one at a time in ten matched programs and their shared code. Question, method
and criteria: [PROTOCOL.md](../../PROTOCOL.md), committed before any mistake was planted.

**Main result: 40% of mistakes gave a silent wrong answer in Blood, 43% in Python with `mypy`, and 46% in plain Python.
The difference from Python with `mypy` is 3 points (95% interval -3 to 9), so we cannot say Blood is better. The
protocol said in advance that this counts against Blood.**

### All kinds together

| What happened | Python | Python + mypy | Blood |
| --- | --- | --- | --- |
| before running | 0% | 29% | 23% |
| stops | 49% | 24% | 33% |
| no effect | 4% | 4% | 4% |
| **silent** | **46%** | **43%** | **40%** |
| silent, 95% interval | 37% to 55% | 34% to 51% | 30% to 48% |
| silent on valid input | 36% | 32% | 29% |
| silent, leaving out `no effect` | 48% | 44% | 41% |
| mistakes planted | 622 | 622 | 604 |

### Difference in `silent`, in percentage points

| Comparison | Difference | 95% interval |
| --- | --- | --- |
| Python minus Blood | 6 | 0 to 13 |
| Python + mypy minus Blood | 3 | -3 to 9 |

### `silent` by kind of mistake

| Mistake | Python | Python + mypy | Blood | planted, Python / Blood |
| --- | --- | --- | --- | --- |
| comparison | 65% | 65% | 62% | 59 / 61 |
| arithmetic | 53% | 52% | 41% | 100 / 91 |
| number | 53% | 53% | 54% | 110 / 110 |
| and-or | 67% | 67% | 57% | 23 / 23 |
| missing not | 45% | 34% | 44% | 20 / 13 |
| missing line | 35% | 33% | 26% | 110 / 110 |
| swapped arguments | 27% | 21% | 19% | 90 / 86 |
| wrong name | 26% | 17% | 16% | 110 / 110 |

### `before running` by kind of mistake

| Mistake | Python | Python + mypy | Blood |
| --- | --- | --- | --- |
| comparison | 0% | 0% | 0% |
| arithmetic | 0% | 29% | 0% |
| number | 0% | 1% | 0% |
| and-or | 0% | 0% | 0% |
| missing not | 0% | 33% | 0% |
| missing line | 0% | 49% | 63% |
| swapped arguments | 1% | 39% | 49% |
| wrong name | 1% | 81% | 73% |

`stops` counts mistakes that crash, hang or wrongly refuse input, without ever giving a silent wrong answer.

## What it means

These points are our reading after seeing the results. They were not tested separately.

- **Blood's compiler and `mypy --strict` caught a similar share** before running: 23% and 29%. `mypy` caught more of the
  arithmetic changes, because it noticed text being subtracted and fractions used as positions. Our Blood programs join
  text another way, so they had no such mistakes to catch.
- **Where Blood looks stronger is while running.** It stops when a count goes below zero or a position is out of
  range. Python carries on with negative counts, and `x[-1]` means the last item. In arithmetic, 41% of Blood's mistakes
  were silent against 52%. In one Python program, the planted mistake printed "size=-1" and carried on.
- **Neither language can see a wrong comparison or a number out by one.** These are valid programs that mean something
  else. About 55 to 65% were silent in both languages. Only tests, or a rule written down by the author, can find them.
- **The programs did not use what is special about Blood.** They are plain translations, with no rules for the compiler
  or a proof tool to check. That is experiment B.

## Checks on the method

- All 22 unchanged programs passed every test through the same machinery, with no false alarm.
- We read a sample of the silent cases and every reason the Blood compiler gave. They were real, not faults of the planter.
  Two of the Python mistakes were not valid Python, and are counted as caught before running.
- The first start of the run was stopped part-way, before anyone looked at its results, because the runner was slow
  enough to risk false timeouts. `score.py` and `planted/run.py` were changed to work out the right answers once, and
  the run began again. No rule or mistake changed.

## Files

`mistakes.jsonl` has every mistake, what caught it and an example of what went wrong. To repeat:
`python planted/run.py TOOLS EMPTY_FOLDER 48`, then `python planted/analyse.py`. It takes about four minutes on 48 cores.
