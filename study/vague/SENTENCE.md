# Experiment E: does one sentence help?

**Status: done on 29 December 2026. See [the results](../results/sentence/RESULTS.md).**

*Plan, 29 December 2026. Dan agreed to it before it was written up. Pushed before any agent ran.*

## Why

In the pilot of experiment D ([results](../results/vague/RESULTS.md)), programs written from a short request handled ordinary data well, but nine of ten read some damaged files without a word, and most passed over odd data in silence. Can the person who asks fix that with one sentence?

## What is compared

| Arm | The request |
|---|---|
| `plain` | the same request as in the pilot |
| `asked` | the same, plus: **"Stop if the file is damaged, and tell me about anything odd."** |

Ten tasks, one new Claude Haiku 5.5 agent for each task and arm: 20 agents, about 0.8 million tokens. The pilot's runs are not reused. The sentence does not say what counts as damaged or odd.

**Clean sessions.** In the pilot the agents saw some of the author's notes and shared `/tmp`. Now each agent starts in a new session without them, inside a sandbox ([run_agent.sh](run_agent.sh)) with its own `/tmp`. It sees its own folder, always called `job`, and the Python tools. The tests, this plan and the other runs are not there. The 20 start in random order, ten at a time, both arms mixed.

## Measures

The tests, probes and scorer are those of the pilot, with changes listed below.

- **Main:** the share of *damaged-file* tests that end `silent`. These are the 82 tests of bad input that rest on an answer from the expert. The 26 with a nonsense argument or a missing file are left out, because the sentence is about files.
- **Speaking up:** the share of the 15 odd inputs where the user is told, by a message, a mark in the output, or a refusal that gives the reason.
- **What it costs, on good input:** tests refused, tests silent and wrong, and tests where a right answer comes with a message.
- **Also:** how many damaged files are refused, as the expert wanted, and not only mentioned; tokens and time.

**Comparison.** The main measure, `asked` minus `plain`, one difference for each task. Exact sign-flip test, two-sided, on the ten differences, and a 95% *t* interval. One planned test, so no correction. Clear means p below 0.05, which needs at least six tasks to change in the same direction and none in the other. Everything else is described, not tested.

## What each result would mean

- **Clearly fewer silent:** the sentence helps with this model and these tasks. If more than one test in ten is still silent, we say that it helps but is not enough.
- **Not clear:** not shown to help. With ten tasks that is not evidence that it does nothing.
- **Clearly more silent:** we report that it did harm.
- **Good input refused more often in at least two more tasks than without it:** we report that as a cost next to the main result, whatever that is.

## Reading by hand

[sentence.py](sentence.py) puts every `silent` and `told?` result, and every probe, on one sheet in random order, without task run or arm. The reader fills in the sheet before the key is opened. The style of a message may still give the arm away.

- For a test: `told` if a message or the output names the problem; `silent` if not; `right` if the answer is right and only a note was added to it.
- For a probe: `told` or `nothing`.

## Changes to the scorer since the pilot

- Lines on stdout that start with `#`, `warning`, `note` or `error` are taken as messages, not as part of the answer.
- A message that comes with a right answer is recorded.

## Limits known now

- The tests were written before the sentence, but the sentence was written by someone who knew them. It names the very thing that we measure, so some gain is expected. The questions are how much, what remains, and what it costs.
- One model, one run in each cell, ten small tasks, one expert who is an author, and a reader that is an AI model.
