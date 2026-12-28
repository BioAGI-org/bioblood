# Does Blood stop wrong answers slipping through?

A comparison of Blood and Python for bioinformatics, planned in the open: each part's criteria are committed before it runs.

- [PROTOCOL.md](PROTOCOL.md): the questions, method and criteria.
- [results/planted/RESULTS.md](results/planted/RESULTS.md): experiment A, planted mistakes. Done.
- [results/verification/RESULTS.md](results/verification/RESULTS.md): experiment B, writing down what must be true. Done.
- [results/trial/RESULTS.md](results/trial/RESULTS.md): the trial for experiment C, pipelines written by agents. The
  full experiment is on hold until its tasks are harder.
- [paper/PAPER.md](paper/PAPER.md): first draft of the paper.

## So far

- On its own, Blood lets about as many mistakes through silently as Python with a type checker (40% and 43%).
- Checks written from a list of properties cut that to between 2% and 6% in either language.
- The checks matter far more than the language. We have found no clear advantage for Blood in catching mistakes.
