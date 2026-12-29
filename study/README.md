# Does Blood prevent silent wrong answers?

A comparison of Blood and Python for bioinformatics. **Start with the [draft paper](paper/PAPER.md).** It is not peer reviewed.

We committed each part's criteria before it ran. The history of this folder came with it, so the commits show the order. `git log -- study` starts at the merge, and `git log e94d264^..ba67129` lists the original ones.

- [PROTOCOL.md](PROTOCOL.md): the questions, method and criteria.
- [results/planted/RESULTS.md](results/planted/RESULTS.md): experiment A, planted mistakes. Done.
- [results/verification/RESULTS.md](results/verification/RESULTS.md): experiment B, writing down what must be true. Done.
- [results/verification-no-list/RESULTS.md](results/verification-no-list/RESULTS.md): experiment B2, the same job without the
  list. Done.
- [results/trial/RESULTS.md](results/trial/RESULTS.md): the trial for experiment C, pipelines written by agents. The
  full experiment is on hold until its tasks are harder.
- [paper/PAPER.md](paper/PAPER.md): draft paper, revised after [four reviews](REVIEW_RESPONSE.md).
- [ERRATA.md](ERRATA.md): known faults in our own materials.
- [vague/PLAN.md](vague/PLAN.md): the next experiment. A plan only.

## So far

- We found no clear difference between the languages. 40% of planted mistakes were silent in Blood, and 43% in Python with a type checker.
- One worked example, with no agent at all, catches 76% of those silent mistakes. It catches nearly all the obvious ones, but only 6 of the 53 subtle ones.
- Agents' checks from a full specification catch 92 to 99%, and the subtle ones too (52 of 53 without a list). We have no evidence that giving them a list of properties helps.
- None of these checks found an error in the science of one task. A reviewer did.
- A bioinformatician agreed with 20 of 34 rules in our task sheets, and disagreed with 10 ([summary](vague/EXPERT_SUMMARY.md)).

The tasks, programs, tests, checks and reviews were all made by AI models. The one human expert so far is an author.
