# What exposes silent errors in AI-written sequence utilities: a worked example, a second look, and the limits of both

*Draft 5, 29 December 2026. Not peer reviewed. Revised after four internal reviews by AI agents; see `REVIEW_RESPONSE.md`. One author, a
bioinformatician, has judged 34 of the rules in the tasks. No outside expert has reviewed the materials.*

**Authors:** Dan Bolser *[further authors and affiliations to be confirmed]*. The software, experiments and this draft were produced with AI agents; see
"Use of AI".

## Abstract

**Background.** AI agents now write scientific software quickly. Some of its errors are silent, which means that the program finishes and gives a wrong answer. We asked whether a stricter programming language, a worked example, or checks written by another agent would expose them.

**Methods.** We wrote ten small sequence utilities in Python and in Blood, a new compiled language with strict checking, with matching structure. A script planted 1,226 small
mistakes, one at a time, by the same rules. Forty AI agents then each wrote checks for one correct program from a detailed task sheet; half were
also given six properties to check. We ran the checks on the 433 mistakes in the ten programs that our hidden tests had shown to be silent. The main measures and
decision rules were committed before each experiment. Several analyses, marked as such, were added after review.

**Results.** We found no clear difference between the languages. Of the planted mistakes, 43% were silent in Python with a type checker and 40% in Blood (difference 3
points, 95% interval −3 to 9). Comparing the output with one worked example, with no agent involved, caught 76% of the silent mistakes (71 to 82%; added after review). It caught 292 of the 313 obvious ones, which broke most ordinary inputs, but only 6 of the 53 that broke only rare cases or bad
input. The agents' checks caught 92% overall with the list of properties and 99% without, and those without caught 52 of the 53. The planned interval for that difference excluded zero, but a stricter test did not support it (p = 0.12). Neither the hidden tests nor
the agents noticed that one task sheet was scientifically wrong. A reviewer did. A bioinformatician then disagreed with 10 of 34 rules in the task sheets. In a pilot,
ten agents wrote programs from a short request and one example. One program gave a silent wrong answer on good input, and nine did on damaged files.
In a further planned comparison with twenty new agents, adding the sentence "Stop if the file is damaged, and tell me about anything odd" cut the share of damaged-file tests that passed in silence from 43% to 2% (difference −41 points, −59 to −22; p = 0.004). No good input was refused, but two thirds of right answers came with a message.

**Conclusions.** For small, fully specified utilities, one trusted worked example exposed most of the obvious planted errors, and an agent's checks were needed for the subtle ones, in either language. We found no evidence that a
list of properties helped. No check written from a specification can find an error in the specification.

## 1. Introduction

When a program crashes, its user knows that something is wrong. When it finishes and gives a wrong answer, that answer can be published. In bioinformatics
such errors are hard to see, because the right answer is often unknown. Software
testing calls this the oracle problem \[1\]. It has long been recognised in bioinformatics, where it has been met by checking relations between runs, first in small programs \[2\] and later in read
aligners \[3\].

AI agents make the problem worse. They can port a library or write a pipeline in minutes, faster than anyone can read the result. If a human
cannot check every line, something else must check the program.

One answer is the programming language. The evidence that stricter languages improve software overall is mixed. A study of bugs in public JavaScript projects estimated that adding types would have
caught 15% of them \[4\]. A large study of GitHub projects found links between language and defects \[5\]. A reanalysis found fewer, with
very small effects \[6\], and the original authors disputed it.

Another answer is testing. Property-based testing checks stated properties on made-up input \[7, 8\]. Language models can write such tests, though not reliably: in one study the best model wrote correct
tests for 21% of the properties in a library's documentation \[9\], and in another, agents found between 42% and 83% of planted bugs \[10\]. A third answer is to have the program written
twice and compare. Independent versions tend to fail together more often than chance predicts \[11\], and this holds for versions written by coding agents, whose shared failures often trace to
unclear parts of the specification \[12\].

Our starting point was BioBlood, a port of parts of Biopython \[13\], by way of its fork biop-ai, to Blood \[14\], a compiled language first published in December
2026. We expected its strict checking to be an advantage. We asked:

1. When a correct program acquires a small mistake, does the language stop it?
2. If an AI agent writes checks for the program, how many of the remaining mistakes are found?
3. Does it help to give the agent a list of what must be true?

After review we added a fourth, which we should have asked first: how many are found by a single worked example?

## 2. Methods

### 2.1 Languages and tools

Blood 0.0.25 is compiled. Its compiler checks types and ownership of memory, requires a function to declare how it can fail and which parts of
the computer it uses, and refuses a `match` that omits a case. While running, a program stops on arithmetic overflow and on
positions out of range. It changes often.

We used Python 3.12, with complete type hints checked by `mypy --strict`. Many Python programs are written without a type checker, so we also
report Python alone.

Before experiment B we tested what each language's tools can establish (Table 1). Blood's compiler accepted an `ensures` rule that was
false, and stopped the program only when the rule was broken at run time. CrossHair \[15\], a tool for Python, found the same error without running
the program normally, and proved a true rule for all inputs.

**Table 1. What the tools can establish.**

| | Blood 0.0.25 | Python 3.12 |
|---|---|---|
| Proof for every input | ranges of numbers (`type ... where`) | some functions, with CrossHair |
| Every input up to a size | `verify` package, or loops | loops |
| Random samples | `verify` package | Hypothesis \[8\] |
| Rules checked while running | `requires`, `ensures` | `icontract`, `deal` |

### 2.2 Programs

We defined ten command-line tasks: trimming and summarising reads, finding open reading frames, checking primers, searching proteins
by local alignment, describing mutations, describing proteins, counting reads by barcode, counting codon usage, removing
duplicate sequences, and cutting DNA with a restriction enzyme. Each has a task sheet of numbered requirements, which includes the
input that must be refused, and one worked example with its input, command and right output. We wrote the examples to be small and to show the main features of each task. Their answers come from the same reference
solution as the answers to the hidden tests.

We wrote a reference solution from the task sheets, without either library, and 274 hidden tests, at least one for every numbered task requirement. Of these, 169 are input to be refused. For eight tasks
we compared the reference with Biopython's fork, BioBlood or the alignment library parasail \[16\], and found no disagreement. That comparison missed an error (Section 3.5).

Each task was then written once in Python and once in Blood, with the same functions doing the same steps and only the standard library.
Reading and refusing input was kept in one shared file for each language. All 20 programs passed all hidden tests. The programs are plain translations, and do not use Blood's distinctive
features, such as number types with limits.

### 2.3 Experiment A: planted mistakes

Planting small mistakes is a standard way to measure how well faults are detected \[17\]. In one study of real faults in Java programs, 73%
were coupled to mistakes of this sort \[18\].

A script made eight kinds of mistake by the same rules in both languages: a changed comparison, changed arithmetic, a whole number out by one, `and`
swapped with `or`, a missing `not`, a missing line, two swapped arguments, and one variable used for another. For each file
and kind it picked ten places at random, or all of them if there were fewer. No mistake was chosen or dropped by hand.

Each altered program was given the first outcome that applied: refused *before running*; *no effect* on any hidden test; *stops*, if at
least one test went wrong but never silently; or *silent*, if at least one test finished normally with a wrong answer, or accepted input that it should
refuse. The definition is broad: some silent mistakes also caused loud failures in other tests. The main measure was the share of planted mistakes that were silent, with each kind weighted equally, and each file
equally within a kind. We resampled the 11 files to obtain 95% intervals. We decided in advance that an interval for Python with `mypy` minus Blood that included zero, or
lay below it, would count against Blood.

### 2.4 Experiment B: checks written by agents, with and without a list of properties

Twenty agents (Claude Haiku 5.5), one for each program and language, received the correct program, its task sheet and example, six properties in plain language, and a page describing the tools
in Table 1 with tested examples. The properties were the same for both languages. One was: "A primer and its reverse complement have the same melting temperature, to within 0.02." Each agent wrote one command that
checks all six, and stated how strong each check was.

Twenty more agents then had the same job without the list, and were asked for checks "that the program is correct". This second set was designed after we knew the results of the first. We decided beforehand what each
result would mean.

All agents were told that the program was correct, that a failing check was therefore a faulty check, and that mistakes would be planted later. So the experiment measures how well agents can
guard a program that works. It does not measure how well they find errors in a program that may not.

We ran each agent's command three times on the correct program, to look for false alarms, and once on every mistake that had been silent in experiment
A for that program and language: 227 in Python and 206 in Blood. The main measure was the share caught, with each program weighted equally, and intervals from
resampling the ten programs. By design this leaves out mistakes that our hidden tests did not notice, and 38 silent mistakes in the shared files.

### 2.5 Pilot of experiment D: programs from vague requests

Ten Claude Haiku 5.5 agents each wrote one Python program from a short request and one worked example, with biop-ai available. The tests were corrected for the faults in Section 3.5. We kept only those whose answer followed from the request or the example, or on
which the expert had agreed with us: 88 of good input and 108 of input to refuse. A wrong answer was silent if no message named the problem. We had planned a larger experiment with second agents, to run only if at least 8 of the 10 programs gave a silent wrong answer on good input.

### 2.6 Experiment E: one more sentence

Twenty new Claude Haiku 5.5 agents wrote the ten programs again, ten from the same requests and ten from requests with one added sentence: "Stop if the file is damaged, and tell me about anything odd." Each ran in a new session without the author's notes, in a sandbox that did not hold the tests. The main measure was the share of damaged-file tests (82, each resting on an answer
from the expert) that ended with no message naming the problem, compared by task with an exact sign-flip test. An AI reader judged the unclear results in random order without being told the arm.

### 2.7 Planning and records

The question, main measures and decision rules of each experiment were committed to version control before it ran; the analysis code for experiment B was committed with its results. The dates come from our own
computer, and the history was made public only when the work was finished, so no outside party can vouch for them. Experiment A was started, stopped before we looked at any result, and restarted, because a slow script risked false
timeouts.

After review we added four analyses: the worked example alone; how much each mistake breaks; intervals from Student's *t* and exact sign-flip tests, which suit ten programs better than resampling; and leaving out one program at a time.

## 3. Results

### 3.1 A trial: agents met requirements that were spelled out

In a trial, eight agents each wrote one of two programs from the task sheets, in Python or Blood, with or without a library. All eight
passed every hidden test (256 of 256 results). The task sheets listed every trap, so the trial could not separate the languages. It did show that a small
model could write correct Blood when given the language guide. The Blood runs used 1.6 times as many tokens.

### 3.2 No clear difference between the languages

**Table 2. What happened to 1,226 planted mistakes.**

| | Python | Python with `mypy` | Blood |
|---|---|---|---|
| Refused before running | 0% | 29% | 23% |
| Stopped, never silent | 49% | 24% | 33% |
| No effect on any test | 4% | 4% | 4% |
| **Silent** | **46%** | **43%** | **40%** |
| 95% interval for silent | 37 to 55% | 34 to 51% | 30 to 48% |

*Shares are weighted as described in Section 2.3, and rounded. 622 mistakes in Python and 604 in Blood.*

Blood had 3 percentage points fewer silent errors than Python with `mypy` (−3 to 9). By our criterion this counts against a clear advantage. It does not show that the
languages are equal: the data are compatible with an advantage of up to 9 points. Against Python alone the difference was 6 points (0.1 to 12.6), which a *t* interval widens to include zero.

Mistakes that change meaning but not type passed both: about 62 to 65% of altered comparisons and 53 to 54% of numbers out by one were silent in either language. For altered arithmetic, 41% of
mistakes were silent in Blood and 52% in Python with `mypy`, a pattern we noticed only afterwards. Blood stops when a count falls below zero, whereas one altered Python program reported a group of size −1 and carried
on.

### 3.3 One worked example caught three quarters of the silent mistakes

A reviewer asked how many silent mistakes the worked example would catch by itself. We ran each altered program on its example and compared the output, with no agent involved. This caught 178 of 227 in Python and 152 of 206 in Blood, or 76%
with each program weighted equally (71 to 82%). Once a trusted answer exists, it takes one command. In 33 of the 330 cases the altered program crashed, hung or refused the example, so the mistake was not silent there.

The example caught obvious mistakes and missed subtle ones (Table 3). Of the mistakes that broke more than half of our tests on good input, it caught 292 of 313. Of those that broke a quarter of them or fewer, or that only affected bad input, it caught 6 of 53. The subtle
ones are the harder problem in practice, because a scientist is likely to notice when nearly every answer is wrong.

**Table 3. Silent mistakes caught, by how much each mistake breaks.** *Added after review. Both languages together.*

| The mistake breaks | Mistakes | One worked example | Agents with the list | Agents without the list |
|---|---|---|---|---|
| over half of the tests on good input | 313 | 292 | 289 | 313 |
| a quarter to a half | 67 | 32 | 66 | 65 |
| a quarter or fewer | 25 | 6 | 23 | 25 |
| none, only bad input is affected | 28 | 0 | 13 | 27 |

The agents' checks raised the share caught from 76% to more than 90%. Most of the gain was in mistakes that broke half or fewer of the tests on good input.

### 3.4 Agents' checks caught most of the rest, and a list of properties did not clearly help

![Silent errors remaining after each kind of check](figure1.png)

**Figure 1.** Share of planted mistakes still giving a silent wrong answer in the ten programs: with the language's own checks; after comparing with one worked example; and after agents' checks, written
with and without a list of properties. The last three are alternatives, not steps. The agents also had the example, and 19 of the 20 without the list used it. Unweighted; mistakes in the shared files are left out.

**Table 4. Silent mistakes caught.** Percentages weight each program equally.

| | Python | Blood | Both |
|---|---|---|---|
| One worked example, no agent *(added after review)* | 78% (178 of 227) | 74% (152 of 206) | 76.2% |
| Agents with the list of properties | 88% (193 of 227) | 96% (198 of 206) | 92.0% |
| Agents without the list | 98% (225 of 227) | 99% (205 of 206) | 98.9% |

There were no false alarms in 120 runs on correct programs.

**Did the list matter?** Agents with it caught 6.9 points fewer. Resampling, our planned method, gave −14.5 to −0.6, which by our own rule would mean that the list did harm. We do not rely on that. Resampling is known to give intervals that are too narrow with so few programs. A *t* interval is −15.3 to 1.5, and a sign-flip test gives p = 0.12. One program (P03, Python) supplied much of the difference. By resampling, leaving
out P03, P07 or P10 brings the interval over zero. By the *t* interval only leaving out P09, the one program where the list seemed to help, excludes zero (−17.1 to −0.1). Our planned second measure, which added the worked example to every run, also included zero (−3.2 points, −7.9 to 0.7). We conclude that there is no evidence that the
list helped, and that it may have hurt.

**Did the language matter?** With the list, Blood did better by 8.5 points on the planned measure (0.7 to 20.3). The same stricter tests do not support that either (−3.7 to 20.7, p = 0.06), and without the list the difference was 1.1 points (−1.8 to
5.0).

**What the agents did.** Many wrote their own version of the program, or of part of it, and compared the two. All 20 agents without the list did so, and at least 12 of the 20 with it, so this does not explain the difference between
the sets. A clearer difference is in bad input. Of the 28 silent mistakes that affect only input which should be refused, agents without the list caught 27 and agents with it caught 13. Few properties mentioned bad input. For the 405
that affect good input, the figures were 403 and 378.

### 3.5 Errors in our own materials

We had treated our programs as correct, because they passed 274 hidden tests. They were not, in two ways that matter.

**A silent error in the code.** Python's `upper()` turns the letter `ß` into `SS`. Our shared Python reader therefore accepts a protein file containing `ß`, and reports two serines that are not there. Our reference solution has the same fault. The
Blood programs refuse the file. Two agents found this. Both had been told that the program was correct, so they recorded it as a known gap, and their checks still pass on the faulty program.

**An error in the science.** Our restriction enzyme task searches for the enzyme's site on the forward strand only. That is right for sites that read the same on both strands. For others, such as BbvCI (`CCTCAGC`), the enzyme also cuts where the
site is on the opposite strand, and our program silently reports no cut. The task sheet said so explicitly, so the reference, the Python program, the Blood program and the hidden tests all agreed with each other. Our comparison with Biopython used
four enzymes that all have symmetrical sites. None of the four agents that checked these programs remarked on it. A reviewer, asked to judge the biology, found it.

**Rules a scientist would not want.** One author, a bioinformatician who had not written the task sheets, then said what a program should do in 34 situations, without being shown our rules for the purpose. The answers matched our sheets in 20, differed in
10, and gave no clear verdict in 4 (`vague/EXPERT_SUMMARY.md`). Agreement was complete on damaged files: stop, and say so. The expert and our sheets often differed on data that is odd but real, such as an unknown amino acid, a gene that runs off the end of a
sequence, or an N in a barcode. Our sheets mostly refused these, or handled them without comment. The expert wanted the program to do its best and tell the user. Every program, test and checking agent had followed our rules.

The other faults are listed in `ERRATA.md`. Two of them are built into the task sheets and so into the tests, as was this one in effect: our results say whether programs and checks agree with the task sheets, not
whether the sheets are right.

### 3.6 Little behaviour was proved

With the list, one of 120 claims was labelled a proof for all inputs, made with CrossHair for a function with 16 possible inputs. Without it, agents made 192 claims and labelled 15 as proofs. Twelve said only that the types were consistent, two were CrossHair
proofs about small functions, and one compared two tables. CrossHair confirmed one function with a loop, but only for barcodes of up to four letters; most loops over text or lists defeated it. Blood proves only ranges of numbers, which no agent managed to apply
here. Most of the work was done by trying every small input, trying random larger ones, and comparing with a second version.

### 3.7 BioBlood

BioBlood was checked in a similar way, with the original library as the reference. In a logged run, 23,675 alignments of sequences derived from real proteins agreed with biop-ai in score and printed layout, and 4.7 million search scores agreed with
parasail. Agreement with an original reproduces its behaviour, right or wrong. Timings are given with the software.

### 3.8 Programs from vague requests failed on damaged files, not ordinary ones

One of the ten programs gave a silent wrong answer on good input, so the larger experiment did not go ahead (`results/vague/RESULTS.md`). That program had one wrong letter in its table for the opposite strand. It passed its worked example and the agent's own six tests, and was wrong only for enzyme sites with certain ambiguous letters.

On damaged files, such as those with repeated names, empty records or digits in a sequence, nine of the ten programs gave at least one silent wrong answer, in 31% of these tests on average. In 9 of 15 cases of odd but real data, the program made a choice and did not tell the user.
The enzyme program did cut on both strands, which our detailed task sheet had wrong.

This is one run for each task, by one model, on utilities that biop-ai mostly covers. The example settled much that the request left open. We corrected one fault in our scorer after the run; it changed one result and not the decision.

### 3.9 One sentence in the request removed most of the silence

| | Request alone | With the sentence |
|---|---|---|
| Damaged-file tests silent | 37 of 82 | 2 of 82 |
| Damaged files refused | 35 of 82 | 69 of 82 |
| Odd but real inputs where the user was told | 6 of 15 | 14 of 15 |
| Good input wrongly refused | 0 of 88 | 0 of 88 |
| Good input, right answer with a message as well | 7 of 88 | 58 of 88 |

Averaged over tasks, the silent share fell from 43.0% to 2.4% (difference −40.6 points, 95% interval −59.1 to −22.2; p = 0.004). Nine tasks improved and one had nothing to improve. The result stayed clear when any message counted as telling the user (p = 0.016) and when only stopping counted (p = 0.031), but not when we
used the first rule for the request alone and the second, stricter one for the sentence (p = 0.125).

The price was noise. Two thirds of right answers now came with a message, some useful and some not, and one message was false: a program said that it counted certain reads as ambiguous when it rightly did not. The sentence names the thing we measured, so a gain was expected; we did not know its size, or whether good files would be refused.

## 4. Discussion

We expected a strict language to prevent silent errors, and a list of properties to help agents find them. We found no clear support for either. One worked example
caught three quarters of the planted silent errors, nearly all of them the obvious kind. An agent's checks, written from a full specification, caught nearly all the rest, including the subtle ones.

A compiler can tell that a program is consistent. It cannot tell that `<` should have been `<=`. That knowledge must come from an example or a description of the problem. Both of ours came from the same specification, so neither could expose an error in it. In our enzyme task, two programs, a reference, a set of tests and four checking agents agreed on an answer that a molecular biologist would reject. Ron and colleagues found the same when many agents wrote one program. Shared
failures often traced to the specification \[12\].

Six practical points follow, for small utilities like these.

- **Start with one worked example whose answer you trust.** It takes one command, and it catches obvious mistakes. Do not take a pass as proof, because it missed 47 of our 53 subtle mistakes.
- **Then ask an agent for checks of rare cases and bad input.** Our worked examples missed most of these mistakes.
- **Have someone who knows the science read the specification.** Tests and checks written from a specification cannot find an error in it.
- **Say in the request that damaged files should stop the program, and that anything odd should be reported.** One sentence did this for our ten tasks. Expect more messages, and check that they are true.
- **When the data is odd but real, make the program say what it did.** A choice that is not stated is also a kind of silent error.
- **Compare with established software on awkward cases, not only typical ones.** Ours used four enzymes of the same kind.

### Limitations

- **Agents guarded correct programs.** They were told that the program was right. Whether they would find an error in a program that may be wrong is a different question, and the more useful one. Our pilot produced too few wrong programs to ask it.
- **The worked examples were written by us**, to show the main features, and their answers came from the same reference as the hidden tests. So they could not disagree with our measure of a wrong answer. In practice
  someone has to establish the right answer first, and a careless example would catch less.
- **We counted only mistakes our hidden tests could see.** Mistakes that none of them noticed (4%) were not given to the agents.
- **The specifications were unusually complete.** Much scientific code starts from a sentence, not a page. The pilot in Section 3.8 is a first step.
- **Ten small, deterministic, single-file utilities are not bioinformatics.** There are no alignments in SAM format, variants, genome coordinates, joins between tables, statistics, random methods or large data. Many real silent errors
  arise in those.
- **Few programs, one run in each cell, one model.** Only large effects could be seen, and one agent's choices could move an average. The two sets of agents ran at different times.
- **One author with an interest.** The same AI model wrote the programs, tests, properties, analysis and BioBlood. The reviewers were the same model again. The one human expert is an author, answered 34 questions and did not read the full materials, and had seen
  earlier reports that gave away two of the answers.
- **Planted mistakes are not real ones**, and the programs did not use Blood's distinctive features.

## 5. Conclusion

For ten small sequence utilities we found no clear difference between two languages in how many mistakes passed silently, and no evidence that a list of properties helped agents to check them. One worked example exposed
three quarters of the silent mistakes but few of the subtle ones. Agents' checks against a full specification exposed more than nine tenths, and the best of them nearly all. None of these exposed an error in the specification itself. That took someone reading it who asked whether the science was right. For programs written from a short request, silence about damaged files was the commoner failure, and one sentence in the request removed most of it.

## Availability

- BioBlood, with this study's protocol, programs, tests, planted mistakes, agents' checks and analysis in the folder `study`: <https://github.com/BioAGI-org/bioblood>
- biop-ai: <https://github.com/BioAGI-org/biop-ai>

## Use of AI

Claude Opus 5.6 wrote BioBlood, the ten programs, the tests, the properties, the analysis and this draft. Claude Haiku 5.5 agents did the trial, wrote the checks in
experiment B and wrote the programs of the pilot and of experiment E. Four more Claude Opus 5.6 agents reviewed earlier versions. Dan Bolser proposed the comparison of Blood and Python, including agents writing pipelines and formal verification, chose the
direction at each stage, approved each experiment, and gave the expert answers in Section 3.5.

## References

1. Barr ET, Harman M, McMinn P, Shahbaz M, Yoo S. The oracle problem in software testing: a survey. *IEEE Transactions on Software Engineering* 2015; 41(5): 507–525. [doi:10.1109/TSE.2014.2372785](https://doi.org/10.1109/TSE.2014.2372785)
2. Chen TY, Ho JWK, Liu H, Xie X. An innovative approach for testing bioinformatics programs using metamorphic testing. *BMC Bioinformatics* 2009; 10: 24. [doi:10.1186/1471-2105-10-24](https://doi.org/10.1186/1471-2105-10-24)
3. Giannoulatou E, Park SH, Humphreys DT, Ho JWK. Verification and validation of bioinformatics software without a gold standard: a case study of BWA and Bowtie. *BMC Bioinformatics* 2014; 15(Suppl 16): S15. [doi:10.1186/1471-2105-15-S16-S15](https://doi.org/10.1186/1471-2105-15-S16-S15)
4. Gao Z, Bird C, Barr ET. To type or not to type: quantifying detectable bugs in JavaScript. *ICSE* 2017: 758–769. [doi:10.1109/ICSE.2017.75](https://doi.org/10.1109/ICSE.2017.75)
5. Ray B, Posnett D, Filkov V, Devanbu P. A large scale study of programming languages and code quality in GitHub. *FSE* 2014: 155–165. [doi:10.1145/2635868.2635922](https://doi.org/10.1145/2635868.2635922)
6. Berger ED, Hollenbeck C, Maj P, Vitek O, Vitek J. On the impact of programming languages on code quality: a reproduction study. *ACM Transactions on Programming Languages and Systems* 2019; 41(4): 1–24. [doi:10.1145/3340571](https://doi.org/10.1145/3340571). The original authors' reply is [arXiv:1911.07393](https://arxiv.org/abs/1911.07393).
7. Claessen K, Hughes J. QuickCheck: a lightweight tool for random testing of Haskell programs. *ACM SIGPLAN Notices* 2000; 35(9): 268–279. [doi:10.1145/357766.351266](https://doi.org/10.1145/357766.351266)
8. MacIver DR, Hatfield-Dodds Z, et al. Hypothesis: a new approach to property-based testing. *Journal of Open Source Software* 2019; 4(43): 1891. [doi:10.21105/joss.01891](https://doi.org/10.21105/joss.01891)
9. Vikram V, Lemieux C, Sunshine J, Padhye R. Can large language models write good property-based tests? [arXiv:2307.04346](https://arxiv.org/abs/2307.04346), 2023.
10. Jing L, Wang X, Zhang L, Du SS. PBT-Bench: benchmarking AI agents on property-based testing. [arXiv:2605.15229](https://arxiv.org/abs/2605.15229), 2026.
11. Knight JC, Leveson NG. An experimental evaluation of the assumption of independence in multiversion programming. *IEEE Transactions on Software Engineering* 1986; SE-12(1): 96–109. [doi:10.1109/TSE.1986.6312924](https://doi.org/10.1109/TSE.1986.6312924)
12. Ron J, Baudry B, Monperrus M. N-version programming with coding agents. [arXiv:2606.20158](https://arxiv.org/abs/2606.20158), 2026.
13. Cock PJA, Antao T, Chang JT, et al. Biopython: freely available Python tools for computational molecular biology and bioinformatics. *Bioinformatics* 2009; 25(11): 1422–1423. [doi:10.1093/bioinformatics/btp163](https://doi.org/10.1093/bioinformatics/btp163)
14. Anomaly. The Blood programming language, version 0.0.25. 2026. <https://github.com/anomalyco/blood>
15. Schanely P. CrossHair: an analysis tool for Python. <https://github.com/pschanely/CrossHair>
16. Daily J. Parasail: SIMD C library for global, semi-global, and local pairwise sequence alignments. *BMC Bioinformatics* 2016; 17: 81. [doi:10.1186/s12859-016-0930-z](https://doi.org/10.1186/s12859-016-0930-z)
17. Jia Y, Harman M. An analysis and survey of the development of mutation testing. *IEEE Transactions on Software Engineering* 2011; 37(5): 649–678. [doi:10.1109/TSE.2010.62](https://doi.org/10.1109/TSE.2010.62)
18. Just R, Jalali D, Inozemtseva L, Ernst MD, Holmes R, Fraser G. Are mutants a valid substitute for real faults in software testing? *FSE* 2014: 654–665. [doi:10.1145/2635868.2635929](https://doi.org/10.1145/2635868.2635929)
