# Does Blood stop wrong answers slipping through?

A comparison of Blood and Python for bioinformatics. Each part's criteria were committed before it ran. The history of this folder came with it, so the commits show the
order: `git log -- study` starts at the merge, and `git log e94d264..8116050` lists the original ones.

- [PROTOCOL.md](PROTOCOL.md): the questions, method and criteria.
- [results/planted/RESULTS.md](results/planted/RESULTS.md): experiment A, planted mistakes. Done.
- [results/verification/RESULTS.md](results/verification/RESULTS.md): experiment B, writing down what must be true. Done.
- [results/verification-no-list/RESULTS.md](results/verification-no-list/RESULTS.md): experiment B2, the same job without the
  list. Done.
- [results/trial/RESULTS.md](results/trial/RESULTS.md): the trial for experiment C, pipelines written by agents. The
  full experiment is on hold until its tasks are harder.
- [paper/PAPER.md](paper/PAPER.md): first draft of the paper.

## So far

- On its own, Blood lets about as many mistakes through silently as Python with a type checker (40% and 43%).
- AI agents asked to check a program against its task sheet caught 99% of those silent mistakes, in either language.
- Giving the agents a short list of properties to check made them worse, not better (92%).
- We have found no clear advantage for Blood in catching mistakes.

The tasks, programs, tests and checks here were all written by AI models, and no human expert has reviewed them yet.
