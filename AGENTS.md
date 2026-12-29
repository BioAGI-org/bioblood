# AGENTS.md

For anyone, or anything, working on BioBlood: a port of
[biop-ai](https://github.com/BioAGI-org/biop-ai) to [Blood](https://github.com/anomalyco/blood).

**The goal is code that is nice to read.** A biologist who knows some Python should be able to
follow it.

## Before you start

Blood is new, so do not write it from memory or by analogy with Rust. Read:

1. `blood guide` and `blood guide language` for the syntax, and `blood guide std` for the
   standard library.
2. [seq.blood](seq.blood). It is the pattern for every other module.
3. The Python you are porting, and its tests. Old, odd-looking behaviour is often deliberate.

## The loop

```sh
blood pkg fetch                  # once, for the package the tests use
blood test                       # while you work
blood check && blood lint        # before you commit; both must be clean
BIOP_AI=/path/to/biop-ai oracle/regenerate.sh   # after changing a script in oracle/
```

## Rules

1. **biop-ai's answers are the reference.** Each module `foo.blood` has two test files:
   - `foo_tests.blood`: a few hand-written examples that show how it is used.
   - `foo_golden_tests.blood`: biop-ai's own answers, written by `oracle/foo.py`. Never edit it
     by hand, and never change an expected answer to make a test pass.
2. **Differences are written down.** If we do not copy the Python, say so in
   [DIFFERENCES.md](DIFFERENCES.md), with the reason.
3. **Plain names.** Follow the Python's names in `snake_case`. Spell words out.
4. **Functions over `str`.** A sequence is an ordinary `str`. Add a type only when it holds
   something a `str` cannot.
5. **Failures are declared.** Use `fails { Error }` with an enum whose variants say what was
   wrong. Do not trap on bad input.
6. **No host access in the library.** Parsers take text, not file names. Files are for programs,
   which go in `programs/`. `caps` in [package.blood](package.blood) enforces this.
7. **Simple before fast.** Optimise only with a measurement, and keep the simple version as a
   test. [bench/compare.py](bench/compare.py) makes the numbers in BENCHMARKS.md.
8. **Report honestly.** Say what you ran, what failed, and what you did not check.

Contributions are offered under both licences in [LICENSE.rst](LICENSE.rst). Keep existing
copyright notices.

The folder [study](study/README.md) is a separate experiment, not part of the library. Write down the method in its `PROTOCOL.md`, and commit
it, before running anything there.
