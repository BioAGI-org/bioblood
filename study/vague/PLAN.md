# Experiment D: vague requests

*Plan, version 3, revised after four reviews (`../REVIEW_RESPONSE.md`). Nothing has run. It starts only when Dan agrees.*

## Why

So far, agents had a full specification and were guarding programs that they were told were correct. Real life is the other way round: two sentences, an example, and a program that
may well be wrong. This experiment starts there.

## Questions

1. How often does a program written from a vague request give a silent wrong answer, on good input and on bad?
2. Does a second agent, who is **not** told that the program is right, reduce that?
3. Is it better if the second agent writes its own version before looking at the first?

The list of properties is dropped. We found no sign that it helped, and it would cost a third more runs.

## Before anything runs

1. **Correct the tasks** in `../ERRATA.md`, in new copies, with hidden tests for each fault. P10 is limited to enzymes whose site reads the same on both strands, and must refuse any other. That is simpler than describing where each strand is
   cut, and it is honest.
2. **An expert fills in `EXPERT_SHEET.md`.** It asks what a program *should* do in 34 situations. It does not show our answers. This decides which hidden tests are fair, and it is the first time a
   human expert judges the science. If the expert says that several behaviours are fine, the test becomes `a choice` and does not count in the main measure.
3. **Split tests that mix choices**, so that a disputed rule, such as whether N counts in GC content, does not spoil a test of ordinary trimming.
4. **Decide what counts as layout.** The example fixes the columns and decimals. A result that differs only in spacing, or in the wording of the header, is scored `layout`, not `silent`.
5. Commit the corrected tasks, expert sheet, tests, scorer **and analysis code**, then ask for a time stamp from outside by pushing to GitHub first.

## Stage 1: pilot (10 agents, about 0.7 million tokens)

One Claude Haiku agent writes each of the ten programs from its request. All use Python with biop-ai available. Each writes down in `ASSUMPTIONS.md` what the request left open.

**Rule, set now:** we go on to stage 2 only if at least 8 of the 10 programs give a silent wrong answer on at least one fair test of good input. The test we use cannot reach p < 0.0167, which the strictest of three comparisons needs, unless at
least 7 tasks change in the same direction. If fewer than 8 programs fail, we stop and report that, or add harder tasks first. Pilot runs are reported, but not
pooled with stage 2.

## Stage 2 (90 agents, about 6 million tokens; needs a separate yes)

| Arm | What the agent does | Runs |
|---|---|---|
| `request` | writes the program from the request | 10 tasks, 3 times |
| `second look` | gets the request, example and that program; checks whether it is right, and fixes it | the same 30 programs |
| `second version` | the same, but first writes its own version without opening the first, then compares the two and settles each difference | the same 30 programs |

Both second agents are told that the program *may or may not* be right. Both must test on at least 200 inputs, and have the same limit on tool calls. The arms run mixed together, not one after the other.

## Measures

- **Main:** share of fair tests **on good input** that end `silent`. A wrong number matters more to a scientist than a badly refused file. A wrong answer counts as `silent` even if the assumption behind it was
  written down, because the output itself gives no warning.
- **Second:** the same for input that should be refused.
- **Also:** the same, leaving out errors whose assumption was written down; subtle and obvious errors apart, as in Table 3 of the paper; whether each second agent broke something that worked; how many of the silent errors the
  worked example would have caught; tokens and time.

**Planned comparisons:** `second look` minus `request`; `second version` minus `request`; `second version` minus `second look`. Each task is averaged over its three runs, giving ten paired differences. We use an exact sign-flip test with
Holm's correction for three comparisons, and *t* intervals. Clear means corrected p below 0.05.

## What each result would mean

- `second look` or `second version` clearly beats `request`: that kind of second agent helps when the request is vague.
- Neither clearly does: **not shown to help**. With ten tasks this is not evidence that it does nothing, and we will give the interval.
- `second version` clearly beats `second look`: writing it twice is worth the cost.
- No clear difference between them: **no difference shown**. We will not say that they are equal.

## Limits known now

One model. Ten small utilities. The requests were written by an AI. The agents cannot ask a question, and a good programmer would.
