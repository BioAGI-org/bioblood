# Experiment D: vague requests

**Status: the pilot ran on 29 December 2026. 1 of 10 programs failed, and the rule needed 8, so stage 2 does not go ahead. See [the results](../results/vague/RESULTS.md).**

*Plan, version 5, 29 December 2026. Revised after four reviews (`../REVIEW_RESPONSE.md`) and an expert's answers (`EXPERT_SUMMARY.md`). Dan has agreed to the pilot. This version was pushed before any agent ran.*

## Why

So far, agents had a full specification and were guarding programs that they were told were correct. In practice an agent often gets two sentences and an example, and the program may be wrong. This experiment starts there.

## Questions

1. How often does a program written from a vague request give a silent wrong answer, on good input and on bad?
2. Does a second agent, who is **not** told that the program is right, reduce that?
3. Is it better if the second agent writes its own version before looking at the first?

The list of properties is dropped. We found no sign that it helped, and it would cost a third more runs.

## Before anything runs

1. **Correct the tasks** in `../ERRATA.md`, in new copies, with hidden tests for each fault. P10 is limited to enzymes whose site reads the same on both strands, and must refuse any other. That is simpler than describing where each strand is cut.
2. **Use the expert's answers to decide which hidden tests are fair.** Done on 29 December: see `EXPERT_SUMMARY.md`.
   - Where the expert agreed with us (20 of 34), the test is fair and counts in the main measure.
   - Where the expert disagreed or gave no verdict, the test is `a choice` and does not count, except 34 (cuts on both strands), which is a matter of fact and is corrected by item 1.
   - A second expert, who is not an author, should answer the sheet if one can be found.
3. **Split tests that mix choices**, so that a disputed rule, such as whether N counts in GC content, does not spoil a test of ordinary trimming.
4. **Decide what counts as layout.** The example fixes the columns and decimals. A result that differs only in spacing, or in the wording of the header, is scored `layout`, not `silent`.
5. Commit the corrected tasks, expert sheet, tests, scorer **and analysis code**, then ask for a time stamp from outside by pushing to GitHub first.

### What was done, and settled, for version 5

- **Tests:** [tests.py](tests.py) has 88 tests of good input and 108 of input to refuse, each with the reason that it is fair, and 15 probes of odd but real input. Tests that rested on a choice are gone, or were rebuilt without it. For example, the genomes have no second start and no unfinished frame above the limit.
- **Faults in ERRATA.md:** 1, 2 and 3 have tests. For 4, genes whose length does not divide by three are tested only with table 1. 5 and 6 are choices, so they are not tested. 7 does not apply, because the request states the conditions. 8 decided which tests are fair.
- **P10 changed from version 4.** The request does not say that only symmetrical sites are allowed, so BbvCI is **good input**. A program passes if it cuts on both strands. If it refuses, or says that it looked at one strand only, it is not silent. Because we knew of this fault in advance, the
  number of failing programs is also given without these three tests. The rule uses the number with them.
- **Layout:** [score.py](score.py) allows for spacing, heading, order of rows, line wrapping, case, the last decimal, other names for the same effect, and 0.01% in a protein's mass, because published tables differ. [check_scorer.py](check_scorer.py) changes one character at a time: every change it lets through is one of these, a rank number, or a point the example leaves open.
- **Trying it out:** our ten Python programs from experiment A fail only where we knew they were wrong: the opposite strand, `ß`, and numbers of 20 digits.
- **Read by hand:** a wrong answer with any message is `told` only if the message names the problem. "Done, 5 reads" does not. Every silent result is also read, in case the output itself carries a warning.
- **Speaking up:** `message` (a warning that names the odd data), `output` (the output marks it, for example as incomplete), `refused` (stops and says why), or `nothing`.
- **Not in the pilot:** the measures that compare agents, and subtle against obvious errors.
- **No second expert was found**, so whether a test is fair rests on one, who is an author.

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

- **What `silent` means here.** The expert's rule was that a choice is acceptable if it is clear to the user. So a result is `silent` only if the program also says nothing: exit code 0, a wrong answer, and no
  message. A wrong answer with a message that names the problem is scored `told`. This is stricter than experiments A and B, where no program gave warnings.
- **Main:** share of fair tests **on good input** that end `silent`. A wrong number matters more to a scientist than a badly refused file. A wrong answer counts as `silent` even if the assumption behind it was
  written down, because the output itself gives no warning.
- **Second:** the same for input that should be refused.
- **Speaking up:** for the odd but real biology of questions 12, 16, 17, 19 to 21 and 23 to 28 and 30, how often the program tells the user what it did, in a message or in its output. There is no single right answer to these, so we score only whether it spoke.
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
