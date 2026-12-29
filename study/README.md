# Silent errors in small bioinformatics programs written by AI agents

It began as a comparison of Blood and Python, and became a study of what to ask for and what to check. **Start with the [draft paper](paper/PAPER.md).** It is not peer reviewed.

We committed each part's criteria before it ran. The history of this folder came with it, so the commits show the order. `git log -- study` starts at the merge, and `git log ba67129` lists the original ones.

- [PROTOCOL.md](PROTOCOL.md): the questions, method and criteria.
- [results/planted/RESULTS.md](results/planted/RESULTS.md): experiment A, planted mistakes. Done.
- [results/verification/RESULTS.md](results/verification/RESULTS.md): experiment B, writing down what must be true. Done.
- [results/verification-no-list/RESULTS.md](results/verification-no-list/RESULTS.md): experiment B2, the same job without the
  list. Done.
- [results/trial/RESULTS.md](results/trial/RESULTS.md): the trial for experiment C, pipelines written by agents. The
  full experiment is on hold until its tasks are harder.
- [results/sentence/RESULTS.md](results/sentence/RESULTS.md): experiment E, one more sentence in the request ([plan](vague/SENTENCE.md)). Done.
- [results/clearer/RESULTS.md](results/clearer/RESULTS.md): experiment F, a clearer sentence ([plan](vague/CLEARER.md)). Done.
- [paper/PAPER.md](paper/PAPER.md): draft paper, with a [supplement](paper/SUPPLEMENT.md) and [our responses to reviews](REVIEW_RESPONSE.md).
- [ERRATA.md](ERRATA.md): known faults in our own materials.
- [results/vague/RESULTS.md](results/vague/RESULTS.md): experiment D, programs written from vague requests. The pilot is done, and by the [plan's](vague/PLAN.md) own rule it stops there.

## So far

- We found no clear difference between the languages. 40% of planted mistakes were silent in Blood, and 43% in Python with a type checker.
- One worked example, with no agent at all, catches 76% of those silent mistakes. It catches nearly all the obvious ones, but only 6 of the 53 subtle ones.
- Agents' checks from a full specification catch 92 to 99%, and the subtle ones too (52 of 53 without a list). We have no evidence that giving them a list of properties helps.
- None of these checks found an error in the science of one task. A reviewer did.
- From a short request and one example, 1 of 10 programs gave a silent wrong answer on good input, but 9 of 10 did on damaged files.
- Adding "Stop if the file is damaged, and tell me about anything odd." cut the share of damaged-file tests passed in silence from 43% to 2%, averaged over tasks. The cost: these programs gave no results for 12 of 26 valid but unusual files (chosen after refusals had been seen), against 1 without the sentence, and two thirds of right answers now came with a message.
- A clearer sentence, "Unusual but valid data is not damage: carry on, and tell me about it", cut refusals of valid files from 10 to 2 of 30, in four tasks. That is promising but not clear (p = 0.125), and three results were wrong instead.
- A bioinformatician agreed with 20 of 34 rules in our task sheets, and disagreed with 10 ([summary](vague/EXPERT_SUMMARY.md)).

The tasks, programs, tests, checks and reviews were all made by AI models. The one human expert so far is an author.
