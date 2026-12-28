# Write down what must be true: checks, more than language, stop silent errors in AI-written bioinformatics code

*First draft, 28 December 2026. Not for circulation. Text in **[square brackets]** needs a decision or a fact from Dan.*

**Authors:** Dan Bolser **[others? affiliation?]**. The software, experiments and this draft were produced with AI agents; see "Use of AI".

## Abstract

**Background.** AI agents now write scientific software quickly. The errors that matter most are silent: the program finishes and gives
a wrong answer. New programming languages promise to prevent such errors. We asked whether the choice of language does so in
bioinformatics, or whether something else matters more.

**Methods.** We compared Python with Blood, a new compiled language with strict checking. We wrote ten small bioinformatics programs in both,
with the same structure, and confirmed them against hidden tests. A script then planted 1,226 small mistakes, one at a time, by the same rules
in each language. Next, 20 AI agents each received one correct program and six plain-language properties that should always hold, and wrote
checks for them. We ran those checks on the 433 mistakes in the ten programs that had been silent. Criteria were
committed to version control before each experiment.

**Results.** The languages alone performed alike: 43% of mistakes were silent in Python with a type checker and 40% in Blood (difference
3 percentage points, 95% interval −3 to 9). Checks written from the properties caught most of what remained. In the ten
programs, silent errors fell from 42% to 6% of planted mistakes in Python and from 39% to 2% in Blood. By our planned measure
the Blood checks caught more (96% against 88%), but most of that gap came from one agent's decision to test a supplied
example. When every program was given that step, the difference was 1.7 points (−0.6 to 4.3). Of 120 claims made by the agents, one was a proof
for all inputs.

**Conclusions.** In these programs, checks written from stated properties did far more to expose silent errors than the choice between two
languages. Small models could write such checks well. Deciding what must be true remains the part that needs scientific judgement.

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
2. If someone states what must be true, and an AI agent turns that into checks, how many of the remaining mistakes are found?
3. Does the language matter to either?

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

### 2.4 Experiment B: checks written from properties

For each of the ten programs we wrote six properties in plain language, the same for both languages. Examples are:

- "A primer and its reverse complement have the same melting temperature, to within 0.02."
- "The fragment lengths add up to the length of the sequence, and none is 0."
- "Adding letters to the end of the target never lowers the score."

We tested nearly all of them on random input before use.

Twenty agents (Claude Haiku 5.5), one for each program and language, received the correct program,
its task sheet, the properties and a page describing the tools in Table 1 with tested examples. Each wrote one command that
checks all six properties, and stated for each how strong the check was: proved for all inputs, checked for all inputs up to a size, checked on samples,
checked while running, or not checked. The agents knew that mistakes would be planted, but not which.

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

### 3.3 Checks written from properties caught most silent mistakes

![Silent errors before and after written checks](figure1.png)

**Figure 1.** Share of planted mistakes giving a silent wrong answer in the ten programs, with the language's own checks and after adding checks
written by AI agents from six properties. Unweighted; mistakes in the shared files are left out.

The agents' checks caught 193 of 227 silent mistakes in Python and 198 of 206 in Blood. In the ten programs, silent errors fell from 42% to 6% of
planted mistakes in Python, and from 39% to 2% in Blood (Figure 1). There were no false alarms in 60 runs on correct programs.

Averaged over programs, the checks caught 88% in Python (75–97%) and 96% in Blood (93–99%), a difference of 8.5 points (0.7 to 20.3). By the planned
measure, then, Blood did better.

We looked for the cause, which was not planned. The primer program accounted for most of the gap, with 13 of 31 caught in Python and 25 of 26 in Blood. The
Blood agent had also compared the program's output with the worked example in the task folder, and that alone caught 12 mistakes. The Python agent had
the same example and did not use it. When we added this comparison to all runs, the shares were 95% and 97%, a difference of 1.7
points (−0.6 to 4.3). We conclude that the gap reflects what one agent chose to check, and not the language.

Many of the mistakes that remained broke none of the six properties. Most often they accepted input that should have been refused, which
few properties mentioned.

### 3.4 Almost nothing was proved

Of the 120 levels claimed, one was a proof for all inputs. It was made with CrossHair in Python, for a function with only 16 possible inputs. Another 88
were checked for all inputs up to a stated size, 30 on samples and one while running. CrossHair did not complete proofs where the code loops over text or
lists. Blood proves only ranges of numbers, which no agent managed to apply here.

In both languages the work was done by simple means: trying every small input, trying many random larger ones, and comparing with a second, simpler version of the
program. On reading the claims we found one that was wrong: a check that split a sequence over two lines, where the property concerned two records.

### 3.5 BioBlood: a case study in checking a port

The same approach was used to build BioBlood, which has modules for sequences, FASTA and FASTQ, sequence and protein measurements,
melting temperature and pairwise alignment. The original library supplied the expected answers. For alignment, about 27,000 random cases agreed with the original in
score, in the number of best alignments and in the order of the first 12. A further 23,777 alignments of sequences derived from real proteins agreed,
and 4.7 million search scores agreed with parasail.

Checking against an original has limits: it reproduces the original's behaviour, right or wrong. We list deliberate differences with the software.

Speed was mixed. On one core, alignment ranged from 2.0 times slower to 1.8 times faster than Biopython's hand-written C. Database search was 27 to 56 times faster
than calling that C aligner in a loop, and 1.2 to 2 times slower than parasail, a specialist library.

## 4. Discussion

We set out expecting a strict new language to prevent errors that Python lets through. For these programs it did not do so clearly. A mature type
checker gave Python much the same protection before running. What changed the outcome was a second kind of information: a statement, in
plain language, of what must be true.

This fits how these mistakes work. A compiler can tell that a program is consistent. It cannot tell that `<` should have been `<=`. That knowledge
belongs to the problem, not the program, and someone has to supply it.

It suggests a division of labour. Agents wrote effective checks at modest cost, about 80,000–90,000 tokens each, in a familiar language and an unfamiliar one. Choosing the
properties took knowledge of the science: that a primer and its reverse complement melt together, or that fragments must sum to the whole. Many such
facts are known to any working biologist and are rarely written into software. We suggest writing them down as part of commissioning a program.

Three practical points follow.

- **State what must be refused.** Most of the mistakes that survived let bad input in.
- **Use the examples you have.** In one program, a single worked example caught 12 mistakes that the agent's property checks had missed.
- **Say how strong a check is.** Tools use the word "proved" for different things. In Blood's `verify` package it means proved for a model that the
  user defines, which may cover only small inputs.

### Limitations

- **There was no comparison without properties.** We did not ask agents to write checks from the task sheet alone. We therefore cannot say how much of the
  effect came from the properties and how much from asking for thorough checks at all. Several agents went beyond the properties and compared the program with a second
  version written from the task sheet. **[This is the most important gap. See the note below.]**
- **One author.** The same AI model wrote the programs, tests, properties and analysis, with an interest in Blood's success. The properties were written after
  seeing the overall results of experiment A and some examples. **[No human expert has yet reviewed the tasks or properties.]**
- **Planted mistakes are not real ones.** They are small and random. Agents and people also misunderstand the task, which no
  planted mistake represents.
- **Small scale.** There were ten short programs, and one agent for each program and language. All agents used one model.
- **One young language.** Blood 0.0.25 is weeks old in public. The result says nothing about languages with stronger provers, such as Dafny or Lean, where models already
  satisfy many formal specifications \[10\].

## 5. Conclusion

For ten small bioinformatics programs, changing the language made little difference to how many mistakes passed silently. Checks written by AI agents from a
short list of stated properties exposed most of them, in either language. Before asking which language an AI should write in, it is worth asking what must
be true of the answer, and writing it down.

## Availability

- BioBlood 0.2.0: <https://github.com/BioAGI-org/bioblood>
- biop-ai: <https://github.com/BioAGI-org/biop-ai>
- Protocol, programs, tests, planted mistakes, agents' checks and analysis: **[not yet public; needs a repository and a DOI]**

## Use of AI

Claude Opus 5.6 wrote BioBlood, the ten programs, the tests, the properties, the analysis and this draft. Claude Haiku 5.5 agents did the trial and wrote the checks in
experiment B. Dan Bolser proposed comparing Blood and Python on pipelines written by agents and assessing formal verification, chose the direction at each stage, and approved
each experiment. **[Dan: please correct this so that it describes your part accurately, and add your review of the results.]**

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

---

## Notes for Dan (remove before sharing)

**The gap to close first.** The title claims that writing properties down is what helps. To support it we need 20 more agents who get
the same job *without* the property list. If they catch as many mistakes, the honest title is "ask the AI for thorough checks". If they catch fewer, the title stands.

**Then:** a human expert should review the ten task sheets and 60 properties, and ideally add one or two of their own.
