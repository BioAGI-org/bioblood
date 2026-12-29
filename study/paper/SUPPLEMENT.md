# Supplement

To [the paper](PAPER.md), draft 8. Section numbers without an S are those of the paper.

## S1. A trial: agents met requirements that were spelled out

In a trial (experiment C), eight agents each wrote one of two programs from the task sheets, in Python or Blood, with or without a library. All eight passed every hidden test (256 of 256 results). The task sheets listed every trap, so the trial could not separate the languages, and the full experiment was not run. It did show that a small model could write correct Blood when given the language guide. The Blood runs used 1.6 times as many tokens. Files: `results/trial`.

## S2. Planted mistakes, in full

**Table S1. What happened to 1,226 planted mistakes.**

| | Python | Python with `mypy` | Blood |
|---|---|---|---|
| Refused before running | 0% | 29% | 23% |
| Stopped, never silent | 49% | 24% | 33% |
| No effect on any test | 4% | 4% | 4% |
| **Silent** | **46%** | **43%** | **40%** |
| 95% interval for silent | 37 to 55% | 34 to 51% | 30 to 48% |

*622 mistakes in Python and 604 in Blood. Each kind of mistake is weighted equally, and each of the 11 files (ten programs and one shared reader) equally within a kind. Rounded.*

The eight kinds were: a changed comparison, changed arithmetic, a whole number out by one, `and` swapped with `or`, a missing `not`, a missing line, two swapped arguments, and one variable used for another. For each file and kind the script picked ten places at random, or all of them if there were fewer.

Against Python alone, Blood had 6 points fewer silent mistakes (0.1 to 12.6). A *t* interval widens this to include zero.

Mistakes that change meaning but not type passed both: about 62 to 65% of altered comparisons and 53 to 54% of numbers out by one were silent in either language. For altered arithmetic, 41% were silent in Blood and 52% in Python with `mypy`, a pattern we noticed only afterwards. Blood stops when a count falls below zero, whereas one altered Python program reported a group of size −1 and carried on.

Files: `results/planted`.

## S3. Agents' checks, in full

**Table S2. Silent mistakes caught.** Percentages weight each program equally.

| | Python | Blood | Both |
|---|---|---|---|
| One worked example, no agent *(not planned)* | 78% (178 of 227) | 74% (152 of 206) | 76.2% |
| Agents with the list of properties | 88% (193 of 227) | 96% (198 of 206) | 92.0% |
| Agents without the list | 98% (225 of 227) | 99% (205 of 206) | 98.9% |

In 33 of the 330 cases that the worked example caught, the altered program crashed, hung or refused the example, so the mistake was not silent there. The 433 mistakes leave out those that our hidden tests did not notice, and 38 silent ones in the shared files.

**Did the list matter?** *Leaving out one program at a time, the t intervals and the sign-flip tests were not planned.* Agents with it caught 6.9 points fewer. Resampling, our planned method, gave −14.5 to −0.6, which by our own rule would mean that the list did harm. We do not rely on that, because resampling gives intervals that are too narrow with so few programs. A *t* interval is −15.3 to 1.5, and a sign-flip test gives p = 0.12. One program (P03, Python) supplied much of the difference. By resampling, leaving out P03, P07 or P10 brings the interval over zero. By the *t* interval, only leaving out P09, the one program where the list seemed to help, excludes zero (−17.1 to −0.1). Our planned second measure, which added the worked example to every run, also included zero (−3.2 points, −7.9 to 0.7). There is no evidence that the list helped, and it may have hurt.

**Did the language matter?** With the list, Blood did better by 8.5 points on the planned measure (0.7 to 20.3). The stricter tests do not support that (−3.7 to 20.7, p = 0.06), and without the list the difference was 1.1 points (−1.8 to 5.0).

**What the agents did.** All 20 agents without the list wrote their own version of the program, or of part of it, and compared the two. At least 12 of the 20 with the list did so too, so this does not explain the difference between the sets.

Files: `results/verification`, `results/verification-no-list`, `results/followup`.

## S4. Little was proved

Before experiment B we tested what each language's tools can establish. Blood's compiler accepted an `ensures` rule that was false, and stopped the program only when the rule was broken at run time. CrossHair \[S1\], a tool for Python, found the same error without running the program normally, and proved a true rule for all inputs.

**Table S3. What the tools can establish.**

| | Blood 0.0.25 | Python 3.12 |
|---|---|---|
| Proof for every input | ranges of numbers (`type ... where`) | some functions, with CrossHair |
| Every input up to a size | `verify` package, or loops | loops |
| Random samples | `verify` package | Hypothesis |
| Rules checked while running | `requires`, `ensures` | `icontract`, `deal` |

Agents with the list labelled one of 120 claims a proof for all inputs, made with CrossHair for a function with 16 possible inputs. Agents without it made 192 claims and labelled 15 as proofs. Twelve of these said only that the types were consistent, two were CrossHair proofs about small functions, and one compared two tables. CrossHair confirmed one function with a loop, but only for barcodes of up to four letters; most loops over text or lists defeated it. Most of the work was done by trying every small input, trying random larger ones, and comparing with a second version.

## S5. A fault that was seen and not reported as one

Python's `upper()` turns the letter `ß` into `SS`, so our shared Python reader accepts a protein file containing `ß` and reports two serines that are not there. The reference has the same fault. The Blood programs refuse the file. Two agents noticed. Both had been told that the program was correct, so they recorded a known gap, and their checks still pass on the faulty program.

## S6. BioBlood

BioBlood was checked against the original library. In a logged run, 23,675 alignments of sequences derived from real proteins agreed with biop-ai in score and printed layout, and 4.7 million search scores agreed with parasail. Agreement with an original reproduces its behaviour, right or wrong. Timings are given with the software.

## S7. Experiment E: unplanned checks

| Check | Script, in `vague` | Output, in `results/sentence` |
|---|---|---|
| Other rules for what counts as telling the user | `sentence_robust.py` | `ROBUST.md` |
| Refusals for another reason; leaving out a task or kinds of damage; the library's reader against silence | `sentence_recheck.py` | `RECHECK.md` |
| Valid but unusual files | `valid_files.py` | `valid_files.md` |
| Kinds of damage | `damage_kinds.py` | `damage_kinds.md` |
| What Biopython 1.89 does with each kind of damage | `library_reader.py` | `library_reader.md` |

Two notes on the counts. Biopython's reader accepts 49 of the 82 damaged files. That is the 47 tests of the eight kinds in Table 2, less an empty table of primers, which it does not read, plus an empty query file and two genes whose length does not divide by three, which were never silent. And the 82 include five tests of tables of primers or barcodes.

The order in which the agents started is in `results/sentence/order.txt`. The rule that the reader finishes before the key is opened is in the plan; that it was kept is our word only.

The expert's 34 answers are summarised in `vague/EXPERT_SUMMARY.md`.

## Reference

S1. Schanely P. CrossHair: an analysis tool for Python. <https://github.com/pschanely/CrossHair>
