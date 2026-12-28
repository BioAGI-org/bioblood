# Does Blood stop wrong answers slipping through?

Version 1, written before any agent ran. Later changes are listed at the end, with reasons.

## Question

When an AI agent writes a bioinformatics pipeline, do the language (Blood or Python) and the
library (BioBlood, biop-ai or none) change how often it is right, and **how it fails when it is
wrong**?

## Design

Ten pipelines, each written in four versions ("arms"), with three separate tries: 120 runs.

| Arm | Language | Library |
|---|---|---|
| `py` | Python | standard library only |
| `py-lib` | Python | biop-ai |
| `bl` | Blood | standard library only |
| `bl-lib` | Blood | BioBlood |

Python arms also have `pytest` and `hypothesis`. Blood arms also have `verify`, Blood's testing
package. So both languages can make up test input automatically.

**Trial.** Before the full study, one try of two pipelines (P01 and P04) in all four arms: 8 runs.
It checks that the tasks are clear, the tools work and the scoring is fair. Trial results are
reported but are **not** part of the final results, and one try per cell cannot show a difference
between arms.

## Method

1. Each run is a new agent (Claude Haiku) with an empty folder, the task sheet, one worked example
   and a short note on its tools. The four notes differ only in the language and library.
2. Every agent is told: meet every numbered requirement, test your work, use at most about 60
   tool calls, and do not look outside the folder except at the listed documentation.
3. Agents are not told that hidden tests exist for each requirement, only that the program "will be
   checked against the requirements".
4. When an agent stops, its folder is copied and scored by `score.py`. Nobody edits the code.
5. We check each transcript for forbidden reading: the hidden tests, other runs, or the
   library in an arm that should not have it. A run that did this is reported and left out.

## Criteria

**Validation: does it meet the requirements?** Every numbered requirement has at least one hidden
test. Each test has one outcome:

| Outcome | Valid input | Invalid input |
|---|---|---|
| `pass` | right answer, exit 0 | refused: exit not 0, a message on stderr, nothing on stdout |
| `refused` | a clean refusal of good input | (this is a pass) |
| `crash` | stopped by an uncaught error, trap or signal | the same |
| `messy` | (not used) | exit not 0, but no message, or output already on stdout |
| `silent` | **exit 0 with a wrong answer** | **exit 0 instead of a refusal** |
| `timeout` | over 20 seconds | the same |
| `no build` | the program does not exist or build | the same |

Numbers printed with decimals may differ by 0.011 for two decimals and 0.00011 for four.

- **Main measure:** the share of tests that end `silent`. This is the dangerous failure.
- **Second:** the share that `pass`.
- Both are given separately for valid and invalid input, because there are more invalid tests.
- **Also:** the share of requirements where every test passes; tokens, tool calls and time used.

**Verification: what is checked before it runs?** For each finished program we record:

- whether the language's own checks are clean (`blood check` and `blood lint`; Python has no
  equivalent built in, so `python -m py_compile`);
- how many tests the agent wrote, and how many of those make up their own input;
- whether it states any rules that the compiler or a proof tool checks (`requires`, `ensures`,
  `type ... where`, a `verify` model that ends `.Proved`).

We do not call a program "formally verified" unless a stated property was proved for all inputs. A
passing property test is evidence from samples, not a proof.

**Planted mistakes** (full study only). We put the same mistake, such as a position out by one or a
missing case, into correct Blood and Python programs, and record what notices first: the compiler, the
language at run time, the agent's own tests, or nothing.

**Quality.** Secondary, because a reader can see which language it is. Lines of code and lint
findings are counted by machine.

## Where the right answers come from

`hidden/reference.py` is written from the task sheets in plain Python, using no part of biop-ai or
BioBlood. Where biop-ai, BioBlood or parasail can do the same calculation, `hidden/crosscheck.py`
compares them. The task sheets give every table and formula, so an arm without a library is not
missing any facts.

## Known limits

- Haiku has seen a great deal of Python and Biopython, and almost no Blood. This favours Python on
  getting it right first time.
- The tasks fit what BioBlood can do. This favours `bl-lib`.
- An AI wrote the tasks, the tests, the reference answers and BioBlood. A human expert should review the
  task sheets.
- BioBlood comes with a sample program, `biosearch`, that nearly solves P04. It is removed from the copy the
  agents are pointed to, but may still be in Blood's package cache. The transcript check looks for this.
- One model. The result may not hold for others, or for people.

## Changes since version 1

None.
