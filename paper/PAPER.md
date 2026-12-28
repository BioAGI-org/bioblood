# Ask for a second version: independent checks by AI agents, more than language, expose silent errors in bioinformatics code

*Draft, 28 December 2026. Not peer reviewed. No human expert has yet reviewed the tasks, tests or properties.*

**Authors:** Dan Bolser *[further authors and affiliations to be confirmed]*. The software, experiments and this draft were produced with AI agents; see
"Use of AI".

## Abstract

**Background.** AI agents now write scientific software quickly. The errors that matter most are silent: the program finishes and gives
a wrong answer. New programming languages promise to prevent such errors. We asked whether the choice of language does so in
bioinformatics, and whether checks written by AI agents do better.

**Methods.** We compared Python with Blood, a new compiled language with strict checking. We wrote ten small bioinformatics programs in both,
with the same structure, and a script planted 1,226 small mistakes in them, one at a time, by the same rules. Forty AI agents then each wrote checks for one
correct program, working from a detailed task sheet. Half were also given six plain-language properties to check. We ran all their checks on the 433
mistakes in the ten programs that had been silent. Criteria were committed to version control before each experiment.

**Results.** The languages alone performed alike: 43% of mistakes were silent in Python with a type checker and 40% in Blood (difference
3 percentage points, 95% interval −3 to 9). Agents given only the task sheet caught 98.9% of the silent mistakes. Agents also given the properties caught
fewer, 92.0% (difference −6.9 points, −14.5 to −0.6). We had expected the opposite. The better agents all compared the program with a second version of their own. The
agents also found a silent error in one of our own programs that our 274 hidden tests had missed. Hardly any behaviour was formally proved.

**Conclusions.** For these programs, having a second agent check the work against a complete specification exposed nearly every silent error, whichever language was
used. A short list of properties narrowed the agents' attention. The strength of the approach depends on the specification, which still needs scientific judgement.

## 1. Introduction

A program that crashes is a nuisance. A program that finishes and gives the wrong answer can end up in a paper. In bioinformatics
such errors are hard to see, because the right answer is often unknown: this is why the program was written. Software
testing calls this the oracle problem \[1\], and it has long been recognised in bioinformatics \[2\].

AI agents sharpen the problem. They can port a library or write a pipeline in minutes, faster than anyone can read the result. If a human
cannot check every line, what should do the checking?

One answer is the programming language. Languages with strict compilers refuse some faulty programs before they run. The evidence that
this improves software overall is mixed. A study of bugs in public JavaScript projects estimated that adding types would have caught 15% of
them \[3\]. A large study of GitHub projects found links between language and defects \[4\]. A reanalysis found fewer, with
very small effects \[5\], and the original authors disputed it.

Another answer is to state what must be true of the result, and test that. Property-based testing does this with made-up input \[6, 7\]. Metamorphic
testing compares related runs, and was applied to bioinformatics programs in 2009 \[2\]. An example is that reversing a protein must not change its weight. Recent
work shows that language models can write property-based tests \[8, 9\], and that they can satisfy formal
verifiers in some languages \[10\], though what is verified may not be what was wanted \[11, 12\].

We compared the two answers directly. Our starting point was BioBlood, a port of parts of Biopython \[13\], by way of
its fork biop-ai, to Blood \[14\], a compiled language first published in December 2026. We expected its strict checking to be an
advantage. We asked:

1. When a correct program acquires a small mistake, does the language stop it?
2. If an AI agent writes checks for the program, how many of the remaining mistakes are found?
3. Does it help to give the agent a list of what must be true?

## 2. Methods

### 2.1 Languages and tools

Blood 0.0.25 is compiled. Its compiler checks types and ownership of memory, requires a function to declare how it can fail and which parts of
the computer it uses, and refuses a `match` that omits a case. While running, a program stops on arithmetic overflow and on
positions out of range. It is new and changes often.

We used Python 3.12, with complete type hints checked by `mypy --strict`. Many Python programs are written without a type checker, so we also
report Python alone.

Before the second experiment we tested what each language's tools can establish (Table 1). Blood's compiler accepted an `ensures` rule that was
false, and stopped the program only when the rule was broken at run time. CrossHair \[15\], a tool for Python, found the same error without running
the program normally, and proved a true rule for all inputs.

**Table 1. What the tools can establish.**

| | Blood 0.0.25 | Python 3.12 |
|---|---|---|
| Proof for every input | ranges of numbers (`type … where`) | some functions, with CrossHair |
| Every input up to a size | `verify` package, or loops | loops |
| Random samples | `verify` package | Hypothesis \[7\] |
| Rules checked while running | `requires`, `ensures` | `icontract`, `deal` |

### 2.2 Programs

We defined ten command-line tasks: trimming and summarising reads, finding open reading frames, checking primers, searching proteins
by local alignment, describing mutations, describing proteins, sorting reads by barcode, counting codon usage, removing
duplicate sequences, and cutting DNA with a restriction enzyme. Each has a task sheet of numbered requirements, which includes the
input that must be refused.

We wrote a reference solution from the task sheets, without either library, and 274 hidden tests, at least one for every numbered task requirement. Where
Biopython's fork, BioBlood or the alignment library parasail \[16\] could do the same calculation, we
compared them with the reference and found no disagreement.

Each task was then written once in Python and once in Blood, with the same functions doing the same steps and only the standard library.
Reading and refusing input was kept in one shared file for each language. All 20 programs passed all hidden tests. The Python passed `mypy --strict`, and
the Blood passed its compiler and style checker.

### 2.3 Experiment A: planted mistakes

Planting small mistakes is a standard way to measure how well faults are detected \[17\]. In one study of real faults in Java programs, 73%
were coupled to mistakes of this sort \[18\].

A script made eight kinds of mistake by the same rules in both languages: a changed comparison, changed arithmetic, a whole number out by one, `and`
swapped with `or`, a missing `not`, a missing line, two swapped arguments, and one variable used for another. For each file
and kind it picked ten places at random, or all of them if there were fewer. No mistake was chosen or dropped by hand.

Each altered program was given the first outcome that applied: refused *before running*; *no effect* on any hidden test; *stops*, if at
least one test went wrong but never silently; or *silent*, if at least one test finished normally with a wrong answer, or accepted input that it should
refuse. The main measure was the share of planted mistakes that were silent, with each kind weighted equally, and each file equally within a kind. We
resampled the 11 files to obtain 95% intervals. We decided in advance that an interval for Python with `mypy` minus Blood that included zero, or
lay below it, would count against Blood.

### 2.4 Experiment B: checks written by agents, with and without a list of properties

For each of the ten programs we wrote six properties in plain language, the same for both languages. Examples are:

- "A primer and its reverse complement have the same melting temperature, to within 0.02."
- "The fragment lengths add up to the length of the sequence, and none is 0."
- "Adding letters to the end of the target never lowers the score."

We tested nearly all of them on random input before use.

For the first set, twenty agents (Claude Haiku 5.5), one for each program and language, received the correct program,
its task sheet, the properties and a page describing the tools in Table 1 with tested examples. Each wrote one command that
checks all six properties, and stated for each how strong the check was: proved for all inputs, checked for all inputs up to a size, checked on samples,
checked while running, or not checked. The agents knew that mistakes would be planted, but not which.

Twenty more agents then had the same job without the list. The programs, task sheets, tools and rules were the same. The only differences were that the
properties were missing and that the instructions asked for checks "that the program is correct". We decided beforehand what each result would mean: if the list
helped, if it made no clear difference, or if it did harm.

We ran each agent's command on the correct program three times, to look for false alarms, and once on every mistake that had been silent in experiment
A for that program and language: 227 in Python and 206 in Blood. The main measure was the share caught, with each program weighted equally, and intervals from
resampling the ten programs in pairs.

### 2.5 Planning and records

The question, method and criteria for each experiment were committed to version control before it ran. Analyses added afterwards are labelled as such below.

## 3. Results

### 3.1 A trial: agents met requirements that were spelled out

In a trial, eight agents each wrote one of two programs from the detailed task sheets, in Python or Blood, with or without a library. All eight
passed every hidden test (256 of 256 results). The task sheets listed every trap, so the trial could not separate the languages. It did show that a small
model could write correct Blood, a language too new to have featured much in its training, given the language guide. The Blood runs used 1.6 times as many
tokens. We therefore turned to planted mistakes.

### 3.2 The languages let similar shares of mistakes through

**Table 2. What happened to 1,226 planted mistakes.**

| | Python | Python with `mypy` | Blood |
|---|---|---|---|
| Refused before running | 0% | 29% | 23% |
| Stopped, never silent | 49% | 24% | 33% |
| No effect on any test | 4% | 4% | 4% |
| **Silent** | **46%** | **43%** | **40%** |
| 95% interval for silent | 37–55% | 34–51% | 30–48% |

*Shares are weighted as described in Section 2.3, and rounded. 622 mistakes in Python and 604 in Blood.*

Blood had 3 percentage points fewer silent errors than Python with `mypy` (−3 to 9), which by our criterion is no clear advantage. Against
Python alone the difference was 6 points (0.1 to 12.6).

The type checker and the Blood compiler caught a similar share. Mistakes that change meaning but not type passed both: about 62–65% of
altered comparisons and 53–54% of numbers out by one were silent in either language.

One pattern favoured Blood, though we noticed it only afterwards. For altered arithmetic, 41% of mistakes were silent in Blood and 52% in Python with
`mypy`. Blood stops when a count falls below zero, whereas one altered Python program reported a group of size −1 and carried on.

### 3.3 Agents' checks caught nearly all silent mistakes, and a list of properties did not help

![Silent errors before and after agents' checks](figure1.png)

**Figure 1.** Share of planted mistakes giving a silent wrong answer in the ten programs: with the language's own checks, and after adding checks written by
AI agents who had the task sheet and six properties, or the task sheet alone. Unweighted; mistakes in the shared files are left out.

**Table 3. Silent mistakes caught by the agents' checks.** Each program counts equally in the percentages.

| | Python | Blood | Both |
|---|---|---|---|
| With the list of properties | 88% (193 of 227) | 96% (198 of 206) | 92.0% |
| Without the list | 98% (225 of 227) | 99% (205 of 206) | 98.9% |

Agents without the list caught more. The difference, with the list minus without, was −6.9 points (−14.5 to −0.6), which by our own criterion means that the list did
harm. Without it, three of 433 silent mistakes escaped. In 120 runs on correct programs there were no false alarms.

With the list, Blood did better than Python by 8.5 points (0.7 to 20.3). Most of that came from one program, for which the Blood agent had also compared the output
with the worked example in the task folder, and the Python agent had not. When we added that comparison to every run, the difference between languages fell to 1.7 points
(−0.6 to 4.3), an analysis we had not planned. Without the list the difference was 1.1 points (−1.8 to 5.0). We conclude that the language made little difference.

The same added comparison, planned this time, reduced the effect of the list to −3.2 points (−7.9 to 0.7). So part of the harm came from agents with the list
not using the example they had been given.

What the agents did suggests why the list did not help. Several who had it checked the six properties and stopped. One noted that a wrong constant in a formula would pass all its
checks, and left it, because this was outside the list. Each of the 20 agents without the list wrote its own reference version of the program from the task sheet and compared
the two, usually on every small input and then on random larger ones.

### 3.4 The agents found errors in our own programs

We had treated the programs as correct, because they passed all 274 hidden tests. The agents found two faults that those tests had missed.

One was a silent error. Python's `upper()` turns the letter `ß` into `SS`, so the Python programs accept a protein file containing `ß`, which the task sheet says to refuse, and
report on two serines that are not there. The Blood programs refuse it. The other was that whole numbers of 19 digits or more were refused in both languages, though the task sheets set no limit.

### 3.5 Hardly any behaviour was proved

Agents stated how strong each check was. With the list, one of 120 claims was a proof for all inputs, made with CrossHair in Python for a function with 16 possible inputs. Without it,
agents made 192 claims and called 15 of them proofs, but 12 of those said only that the types were consistent. Two were CrossHair proofs about small functions, and one was a comparison of two tables.

CrossHair did not complete proofs where the code loops over text or lists. Blood proves only ranges of numbers, which no agent managed to
apply here. In both languages the work was done by simple means: trying every small input, trying many random larger ones, and comparing with a second
version. On reading the claims made with the list we found one that was wrong: a check that split a sequence over two lines, where the property concerned two records.

### 3.6 BioBlood: a case study in checking a port

The same approach was used to build BioBlood, which has modules for sequences, FASTA and FASTQ, sequence and protein measurements,
melting temperature and pairwise alignment. The original library supplied the expected answers. For alignment, about 27,000 random cases agreed with the original in
score, in the number of best alignments and in the order of the first 12. A further 23,777 alignments of sequences derived from real proteins agreed,
and 4.7 million search scores agreed with parasail.

Checking against an original has limits: it reproduces the original's behaviour, right or wrong. We list deliberate differences with the software.

Speed was mixed. On one core, alignment ranged from 2.0 times slower to 1.8 times faster than Biopython's hand-written C. Database search was 27 to 56 times faster
than calling that C aligner in a loop, and 1.2 to 2 times slower than parasail, a specialist library.

## 4. Discussion

We began with two expectations, and the results supported neither. A strict new language did not clearly prevent silent errors that Python with a mature type checker let through. A
list of properties, written by an author who knew the programs well, made the agents' checks weaker.

The first result fits how these mistakes work. A compiler can tell that a program is consistent. It cannot tell that `<` should have been `<=`. That knowledge belongs to the
problem, and must come from a description of it.

The second result surprised us. The task sheets were already a good description, with numbered requirements, formulas and tables. Against that background, six properties said little that
was new, and may have told the agents when to stop. We do not conclude that properties are useless. We conclude that a partial list can take the place of a whole specification in an agent's
attention, and that this costs something.

What worked was a second version, written by a different agent from the same specification, and compared with the first on many inputs. Comparing independent versions is an old idea, and
it was once expensive. Here it cost about 85,000 tokens for each program. It is also how we checked BioBlood, with the original library as the second version.

Four practical points follow.

- **Write a complete specification, including what must be refused.** It served both to write the programs and to check them.
- **Ask another agent for a second version, and compare.** Ask it to establish that the program is correct, not only that certain things are true of it.
- **If you give a list, say that it is not complete.** We have not tested whether this is enough.
- **Do not take "all tests pass" as proof.** Our own hidden tests missed a silent error.

### Limitations

- **The specifications were unusually complete.** Much scientific code starts from a sentence, not a page. A list of properties may help when the task is vague. That is the next
  experiment to do.
- **We did not test the second version on its own.** Every agent without the list wrote one, so it is the likely reason for their success, but other things may have
  contributed.
- **A second version shares misunderstandings.** If the specification is wrong, or both agents read it the same way, both versions will be wrong together. Our planted mistakes cannot show this.
- **One author.** The same AI model wrote the programs, tests, properties and analysis, with an interest in Blood's success. The properties were written after
  seeing the overall results of experiment A and some examples. No human expert has yet reviewed the tasks or properties.
- **Planted mistakes are not real ones.** They are small and random. The agents knew that mistakes would be planted.
- **Small scale.** There were ten short programs, and one agent for each program, language and set of instructions. All agents used one model. The two sets ran at different times.
- **One young language.** Blood 0.0.25 is weeks old in public. The result says nothing about languages with stronger provers, such as Dafny or Lean, where models already
  satisfy many formal specifications \[10\].

## 5. Conclusion

For ten small bioinformatics programs, changing the language made little difference to how many mistakes passed silently, and a list of properties to check made matters worse. A second agent, given
a complete specification and asked to establish that the program was correct, exposed 99% of them. Before asking which language an AI should write in, it is worth writing down fully what
the program should do, and having it checked twice.

## Availability

- BioBlood, with this study's protocol, programs, tests, planted mistakes, agents' checks and analysis in the folder `study`: <https://github.com/BioAGI-org/bioblood>
- biop-ai: <https://github.com/BioAGI-org/biop-ai>

## Use of AI

Claude Opus 5.6 wrote BioBlood, the ten programs, the tests, the properties, the analysis and this draft. Claude Haiku 5.5 agents did the trial and wrote the checks in
experiment B. Dan Bolser proposed the comparison of Blood and Python, including agents writing pipelines and formal verification, chose the direction at each stage, and approved
each experiment.

## References

1. Barr ET, Harman M, McMinn P, Shahbaz M, Yoo S. The oracle problem in software testing: a survey. *IEEE Transactions on Software Engineering* 2015; 41(5): 507–525. [doi:10.1109/TSE.2014.2372785](https://doi.org/10.1109/TSE.2014.2372785)
2. Chen TY, Ho JWK, Liu H, Xie X. An innovative approach for testing bioinformatics programs using metamorphic testing. *BMC Bioinformatics* 2009; 10: 24. [doi:10.1186/1471-2105-10-24](https://doi.org/10.1186/1471-2105-10-24)
3. Gao Z, Bird C, Barr ET. To type or not to type: quantifying detectable bugs in JavaScript. *ICSE* 2017: 758–769. [doi:10.1109/ICSE.2017.75](https://doi.org/10.1109/ICSE.2017.75)
4. Ray B, Posnett D, Filkov V, Devanbu P. A large scale study of programming languages and code quality in GitHub. *FSE* 2014: 155–165. [doi:10.1145/2635868.2635922](https://doi.org/10.1145/2635868.2635922)
5. Berger ED, Hollenbeck C, Maj P, Vitek O, Vitek J. On the impact of programming languages on code quality: a reproduction study. *ACM Transactions on Programming Languages and Systems* 2019; 41(4): 1–24. [doi:10.1145/3340571](https://doi.org/10.1145/3340571). The original authors' reply is [arXiv:1911.07393](https://arxiv.org/abs/1911.07393).
6. Claessen K, Hughes J. QuickCheck: a lightweight tool for random testing of Haskell programs. *ACM SIGPLAN Notices* 2000; 35(9): 268–279. [doi:10.1145/357766.351266](https://doi.org/10.1145/357766.351266)
7. MacIver DR, Hatfield-Dodds Z, et al. Hypothesis: a new approach to property-based testing. *Journal of Open Source Software* 2019; 4(43): 1891. [doi:10.21105/joss.01891](https://doi.org/10.21105/joss.01891)
8. Vikram V, Lemieux C, Sunshine J, Padhye R. Can large language models write good property-based tests? [arXiv:2307.04346](https://arxiv.org/abs/2307.04346), 2023.
9. Jing L, Wang X, Zhang L, Du SS. PBT-Bench: benchmarking AI agents on property-based testing. [arXiv:2605.15229](https://arxiv.org/abs/2605.15229), 2026.
10. Bursuc S, Ehrenborg T, Lin S, et al. A benchmark for vericoding: formally verified program synthesis. [arXiv:2509.22908](https://arxiv.org/abs/2509.22908), 2025.
11. Vempaty A, Sompalle H, Tayal M, et al. Verified but vacuous: three failure surfaces of LLM-driven verified code generation. [arXiv:2611.05590](https://arxiv.org/abs/2611.05590), 2026.
12. Wang W, Chen S, Sun Z, Feng S. Are LLM-generated formal specifications faithful to their requirements? A study on bimodal formal specification generation. [arXiv:2610.32053](https://arxiv.org/abs/2610.32053), 2026.
13. Cock PJA, Antao T, Chang JT, et al. Biopython: freely available Python tools for computational molecular biology and bioinformatics. *Bioinformatics* 2009; 25(11): 1422–1423. [doi:10.1093/bioinformatics/btp163](https://doi.org/10.1093/bioinformatics/btp163)
14. Anomaly. The Blood programming language, version 0.0.25. 2026. <https://github.com/anomalyco/blood>
15. Schanely P. CrossHair: an analysis tool for Python. <https://github.com/pschanely/CrossHair>
16. Daily J. Parasail: SIMD C library for global, semi-global, and local pairwise sequence alignments. *BMC Bioinformatics* 2016; 17: 81. [doi:10.1186/s12859-016-0930-z](https://doi.org/10.1186/s12859-016-0930-z)
17. Jia Y, Harman M. An analysis and survey of the development of mutation testing. *IEEE Transactions on Software Engineering* 2011; 37(5): 649–678. [doi:10.1109/TSE.2010.62](https://doi.org/10.1109/TSE.2010.62)
18. Just R, Jalali D, Inozemtseva L, Ernst MD, Holmes R, Fraser G. Are mutants a valid substitute for real faults in software testing? *FSE* 2014: 654–665. [doi:10.1145/2635868.2635929](https://doi.org/10.1145/2635868.2635929)

