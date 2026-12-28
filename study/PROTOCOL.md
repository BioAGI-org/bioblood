# Does Blood stop wrong answers slipping through?

Version 4. Each version was committed before the experiment it describes.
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

## Experiment B: writing down what must be true

**Question.** Experiment A left about 40% of mistakes silent in both languages. If someone writes down what must be true of a
program, and checks it with the strongest tools of the language, how many of those mistakes are noticed? Does the language matter?

**What the tools can do.** We tested this before writing the rules below, because it decides what may be called a proof.

| | Blood 0.0.25 | Python 3.12 |
|---|---|---|
| Proof for every input | ranges of numbers, `type .. where` | CrossHair, when it says `Confirmed over all paths` |
| Every input up to a size | `verify` `explore`, which calls it `Proved`; loops | loops |
| Random samples | `verify.property` | `hypothesis` |
| Rules checked while running | `requires`, `ensures` | `icontract`, `deal` |

Blood's compiler accepted an `ensures` rule that was false, and stopped the program when it ran. CrossHair found the same mistake in
the Python by itself. So neither language proves a whole program correct, and we do not call the result formal verification
unless a property reaches the first row.

**Runs.** Twenty: the ten matched programs of experiment A in each language, one Claude Haiku agent each. Each gets the correct
program, its task sheet, six properties in plain words (`verification/properties`, the same for both languages) and a page on
its tools with a tested example of each. It writes `./verify` and claims a level for each property. The agents know that their
checks will be judged by planted mistakes, but not which. All instructions are in `verification/`.

**Mistakes.** Every mistake from experiment A in these ten programs that ended `silent` in its language, with `mypy` for Python.
`verification/score.py` puts each one, alone, into the agent's folder and runs `./verify`. It is caught if `./verify` exits
with anything but 0 or takes over 300 seconds. Mistakes in the shared file are not used, because agents were told not to touch it.

**Main measure.** The share of these mistakes that are caught. Each program counts equally. We give Blood minus Python, with a 95%
interval from resampling the ten programs in pairs. An interval that includes zero means no clear difference.

**Also given.** The share of all mistakes still silent after both experiments; the level claimed for each property; claims
that are wrong, from reading them all; tokens, tool calls and time.

**Fairness.** `./verify` also runs three times on the correct program. If any of those fails, it is a false alarm, and that run
counts as catching nothing. If an agent changed a line that a mistake needs, that mistake is left out and counted.

**Limits.** One agent for each program and language. The two languages have different sets of silent mistakes. The properties were
written by the author of the programs, who had seen the overall results of experiment A and about 20 examples, but not
the full list of mistakes. The Python agents know their tools from training, and the Blood agents do not.

## Experiment B2: the same job without the list

**Question.** Did the list of properties help, or would agents that are simply asked for thorough checks catch as many mistakes?

**Runs.** Twenty more Claude Haiku agents, one for each program and language, as in B. The folder, program, task sheet, page on tools, rules,
limits and warning about planted mistakes are the same. There are two differences: the folder has no `PROPERTIES.md`, and the
instructions (`verification/PROMPT-no-list.md`) ask for checks "that the program is correct" where B asked for checks of each property. The
instructions do not suggest that the agent write its own list.

**Mistakes and scoring.** The same 433 mistakes and the same script as B, including three runs on the correct program.

**Main measure.** The share caught with the list (from B) minus the share caught without it. Each program counts equally, and the two
languages equally within a program. The 95% interval comes from resampling the ten programs.

**What each result would mean, decided now:**

- The whole interval is above zero: the list helps, and the paper's title stands.
- The interval includes zero: we have not shown that the list helps. The title and conclusions must change to say that asking an agent for
  thorough checks is what helped.
- The whole interval is below zero: the list does harm, and the paper must say so.

**Second measure.** The same, after adding a comparison with the supplied example to every run (`verification/with_example.py`), because in B that one step
explained most of the difference between languages. This time it is planned.

**Also given.** Results by language, and the kinds of check the agents chose.

**Limits.** One agent for each cell, as in B. The two sets of agents ran at different times. The task sheets are detailed, so they already say much of what must
be true. A vaguer task could give a different answer.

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

**Version 3, 28 December 2026, after experiment A and before any verification agent ran.** Experiment B is now fully described.
The first sketch said each property would be broken by its own planted mistake. We use the silent mistakes of experiment A instead, because they
were chosen by a machine and are the ones that matter.

**Version 4, 28 December 2026, after experiment B and before any agent of B2 ran.** B gave every agent the list, so it could not show whether the list
mattered. B2 adds that comparison.

**Note, 28 December 2026, after review.** No new experiment. Three analyses were added that were not planned: the worked example alone, *t* intervals and sign-flip tests, and leaving out one program at a time
(`followup/`, `results/followup/`). The next experiment, D, is only a plan (`vague/PLAN.md`).
