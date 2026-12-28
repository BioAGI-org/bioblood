# Does Blood stop wrong answers slipping through?

Version 2. Version 1 was committed before any agent ran, and version 2 before any mistake was planted.
Changes and their reasons are at the end.

The study has three experiments. **A** plants mistakes, **B** tests formal verification, and **C** has agents
write pipelines. A runs first.

## Question

When an AI agent writes a bioinformatics pipeline, do the language (Blood or Python) and the
library (BioBlood, biop-ai or none) change how often it is right, and **how it fails when it is
wrong**?

## Experiment A: planted mistakes

**Question.** When a correct program gets a small mistake, does the language stop it, or does the program carry on
and give a wrong answer?

**Programs.** The ten pipelines, each written once in Python and once in Blood by the same author (Claude Opus), with the
same functions doing the same steps, plus one shared file for each language. Both use only the standard library. All
pass every hidden test. The Python has complete type hints and passes `mypy --strict`. The Blood passes `blood check` and
`blood lint`.

**Mistakes.** `planted/mutate.py` makes one at a time, by the same rules in both languages: a comparison changed (`<` to
`<=`, `==` to `!=`), arithmetic changed (`+` to `-`, `*` to `/`), a whole number out by one, `and` swapped with `or`, a
`not` missing, a line missing, two arguments swapped, and one variable used in place of another. For each file and kind,
10 places are picked at random, or all of them if there are fewer. No mistake is chosen or dropped by hand.

**Outcome.** Each planted program gets the first of these that fits:

| Outcome | Meaning |
|---|---|
| `before running` | the checker refuses it |
| `no effect` | every hidden test still passes. The mistake may be harmless, or our tests may miss it |
| `stops` | at least one hidden test goes wrong, and none of them silently: it crashes, refuses or hangs |
| `silent` | at least one hidden test gets exit 0 with a wrong answer, or exit 0 for input it should refuse |

**Three columns.** Python as it comes (`py_compile` only), Python with `mypy --strict`, and Blood (`blood check`). Many
Python programs are written without `mypy`, but it is the fair rival.

**Main measure.** The share of all planted mistakes that end `silent`. Each kind of mistake counts equally, and each file
counts equally within a kind. Fewer is better. We give 95% intervals by resampling the 11 files, because mistakes in
one file are alike.

**Also given:** the same by kind of mistake; the share that are silent *on valid input*; and the main measure with
`no effect` left out.

**What would count against Blood:** an interval for (Python with `mypy`) minus (Blood) that includes zero or lies below it.

**Limits.** One author wrote both sets, and has an interest in Blood. Eleven files is few. Random small mistakes are not
the same as the mistakes people or agents make. The mistakes do not touch code inside text such as `f"{x + 1}"` in either
language. A mistake refused before running might have been harmless.

## Experiment B: formal verification (not started)

Agents get a correct program and a list of properties in plain words, such as "the trimmed read is never longer than the
read", and are asked to establish each one with the strongest tool their language has. For each property we record whether
the claim covers all inputs (a proof), all inputs up to a size, or samples only; and whether it is true, by planting
mistakes that break it. The properties will be fixed and committed first.

## Experiment C: pipelines written by agents

### Design

Ten pipelines, each written in four versions ("arms"), with three separate tries: 120 runs.

| Arm | Language | Library |
|---|---|---|
| `py` | Python | standard library only |
| `py-lib` | Python | biop-ai |
| `bl` | Blood | standard library only |
| `bl-lib` | Blood | BioBlood |

Python arms also have `pytest` and `hypothesis`. Blood arms also have `verify`, Blood's testing
package. So both languages can make up test input automatically.

**On hold.** The trial, below, showed that these tasks are too easy. Before the full study the task sheets will be
replaced by short, realistic requests that do not list the traps; each agent will then be asked for a change to its
program; and the library arms will have to use their library.

**Trial.** Before the full study, one try of two pipelines (P01 and P04) in all four arms: 8 runs.
It checks that the tasks are clear, the tools work and the scoring is fair. Trial results are
reported but are **not** part of the final results, and one try per cell cannot show a difference
between arms.

### Method

1. Each run is a new agent (Claude Haiku) with an empty folder, the task sheet, one worked example
   and a short note on its tools. The four notes differ only in the language and library.
2. Every agent is told: meet every numbered requirement, test your work, use at most about 60
   tool calls, and do not look outside the folder except at the listed documentation.
3. Agents are not told that hidden tests exist for each requirement, only that the program "will be
   checked against the requirements".
4. When an agent stops, its folder is copied and scored by `score.py`. Nobody edits the code.
5. We check each transcript for forbidden reading: the hidden tests, other runs, or the
   library in an arm that should not have it. A run that did this is reported and left out.

### Criteria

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

## Changes

**Version 2, 28 December 2026, after the trial and before any mistake was planted.** All eight trial programs passed every
hidden test, so experiment C as designed could not tell the arms apart. Planted mistakes became the main experiment,
formal verification became an experiment of its own, and C is on hold until it is harder.
