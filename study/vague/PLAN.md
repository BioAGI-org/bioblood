# Experiment D: vague requests

*Plan, version 1. Nothing has run. To be reviewed, then copied into PROTOCOL.md and committed before the first agent starts.*

## Why

Our result so far is that agents checked programs very well when they had a complete specification. Most scientists do not write one. They write two
sentences and give an example. This experiment starts from there. It also tests two claims that the paper makes without evidence: that the
complete specification matters, and that writing a second version is what makes checking work.

## Questions

1. How often does a program written from a vague request give a silent wrong answer?
2. Which of these helps, and by how much: a complete specification, a list of properties, or a second agent?
3. If a second agent helps, is it because it writes its own version, or would any second look do?

## Design

The ten tasks of the earlier experiments. For each there is now also a short request in a scientist's words (`requests/`), with the command and the same
worked example. The request fixes the science choices that no one could guess, such as which melting temperature method. It does not mention traps: bad files,
odd letters, ties, sequences that match across the join of a plasmid.

All agents use Python with its standard library and biop-ai, because that is what a scientist would have. We found no clear difference between languages, and leaving one
out halves the cost.

| Arm | What the agent gets | What it does | Runs |
|---|---|---|---|
| `request` | the request and example | writes the program | 10 |
| `request + list` | the same, and the six properties of experiment B | writes the program | 10 |
| `specification` | the full task sheet and example | writes the program | 10 |
| `+ second look` | the request, example and the finished program from `request` | checks it is correct, and fixes it | 10 |
| `+ second version` | the same | first writes its own version without opening the first, then compares the two on many inputs, settles each difference from the request, and fixes the program | 10 |

Fifty Claude Haiku agents, about 3.5 million tokens. The two checking arms start from the same ten programs, so they are compared like with like.

Each agent may ask nothing. That is a limit: a good human programmer would ask. So every agent is told to write down, in `ASSUMPTIONS.md`, each decision that
the request left open. We report whether each silent error had been written down there, because an assumption that is stated is no longer silent.

## Which hidden tests are fair

The 274 hidden tests were written for the full task sheets. With only a request, some are unfair: nobody could know that codons with an `N` should be skipped. So
before any agent runs, each test is put in one of two groups by raters who see the request, the example and the test, but not each other's answers:

- **Expected:** a careful expert would call any other result wrong. For example, a FASTQ file cut off half way must not be summarised as if it were whole.
- **A choice:** more than one behaviour is reasonable.

Three raters. A test is `expected` if at least two say so. We report how often they agree. The main measure uses only `expected` tests. Ratings are committed before the
first agent runs.

## Measures

- **Main:** for each arm, the share of `expected` tests that end `silent`, with each task counted equally.
- **Planned comparisons**, each with a 95% interval from resampling the ten tasks in pairs:
  1. `specification` minus `request`
  2. `request + list` minus `request`
  3. `second version` minus `second look`
- **Also:** the share that pass; the same for tests that are `a choice`; how many silent errors were written down as assumptions; tokens and time.

Three comparisons on one set of tasks give three chances of a false finding. We call a comparison clear only if its 98.3% interval leaves out zero, and give the 95%
interval as well.

## What each result would mean

- (1) below zero: a complete specification prevents silent errors, and the paper may say so. Includes zero: it may not.
- (2) below zero: a list helps when the request is vague, which would limit the claim from experiment B2. Above zero: it harms here too.
- (3) below zero: a second version is better than a second look, and the paper's title has support. Includes zero: the title must change to something like "ask for a
  second look".

## Limits known now

One run for each cell. One model. Tasks written by an AI. The raters are AI models too, unless a human expert joins them. Ten tasks can only show large differences.
