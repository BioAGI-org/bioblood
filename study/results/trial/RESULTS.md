# Trial results, 28 December 2026

One try each of P01 (trim reads) and P04 (protein search) in four arms. Eight runs by
`claude-haiku-5-5`. Method and criteria: [PROTOCOL.md](../../PROTOCOL.md), committed before the runs.

**Every program passed every hidden test. The trial found no difference in correctness, and these
tasks are too easy to find one.**

## Validation

| Run | Valid input passed | Invalid input refused | Silent wrong answers |
|---|---|---|---|
| P01 `py` | 10 of 10 | 22 of 22 | 0 |
| P01 `py-lib` | 10 of 10 | 22 of 22 | 0 |
| P01 `bl` | 10 of 10 | 22 of 22 | 0 |
| P01 `bl-lib` | 10 of 10 | 22 of 22 | 0 |
| P04 `py` | 14 of 14 | 18 of 18 | 0 |
| P04 `py-lib` | 14 of 14 | 18 of 18 | 0 |
| P04 `bl` | 14 of 14 | 18 of 18 | 0 |
| P04 `bl-lib` | 14 of 14 | 18 of 18 | 0 |

## Effort

| | Tokens (mean) | Seconds (mean) |
|---|---|---|
| Python, 4 runs | 51,307 | 88 |
| Blood, 4 runs | 80,138 | 187 |

Blood took 1.6 times the tokens and 2.1 times the time. Part of that is reading the language guide.
Agents ran side by side, so the times are rough. Each run is in [usage.tsv](usage.tsv).

## Verification

| | Python, 4 runs | Blood, 4 runs |
|---|---|---|
| Wrote a test file | 4 | 1 |
| Used tests that make up their own input, in that file | 4 | 0 |
| Stated a rule for the compiler or a proof tool to check | none available | 0 |
| Language's own checks clean | not applicable | 4 of 4 `check`; 2 of 4 `lint` with no advice |

So nobody formally verified anything. The agents did not use the features we want to study.

## Problems with the design

1. **Too easy.** The task sheets list every trap, so the agents avoided them all.
2. **The library arms are not really library arms.** Only 1 of 4 used its library. Three agents wrote
   their own code, because the exact rules were simpler to follow that way or to be sure of matching them.
3. **Verification was optional**, so Blood agents skipped it.

## Audit

No agent's commands mention the hidden tests, the scorer or `biosearch`. Some wrote scratch files in `/tmp`,
against the rules. The P04 `bl-lib` agent wrote a Python program to check its Blood one, which the rules
did not clearly allow. File paths outside each folder are in [audit.jsonl](audit.jsonl); that list also
contains scraps of code such as `..end`, which are not paths.
