# Silent errors in small bioinformatics programs written by AI agents: what to ask for, and what to check

*Draft 6, 29 December 2026. Not peer reviewed. Earlier drafts had four internal reviews by AI agents; see `REVIEW_RESPONSE.md`. One author, a bioinformatician, has judged 34 of the rules in the tasks. No outside expert has reviewed the materials.*

**Authors:** Dan Bolser *[further authors and affiliations to be confirmed]*. The software, experiments and this draft were produced with AI agents; see "Use of AI".

## Abstract

**Background.** AI agents now write small scientific programs in minutes. Some of their errors are silent: the program finishes, gives a wrong answer or accepts a file that it should not, and says nothing. We asked where silent errors arise, whether a better request prevents them, and which checks expose them.

**Methods.** In a randomised-order comparison, twenty AI agents wrote programs for ten sequence-analysis tasks from a short request and one worked example. Half the requests had one more sentence: "Stop if the file is damaged, and tell me about anything odd." Separately, we planted 1,226 small mistakes in matched Python and Blood programs, Blood being a new, strict, compiled language. We measured how many passed in silence, and how many were caught by one worked example and by checks that forty agents wrote. Main measures and decision rules were committed before each experiment. Analyses added later are marked.

**Results.** Programs from the short request were nearly always right on good files (87 of 88 tests), but 43% of damaged-file tests passed in silence. All of these were files that Biopython's own reader accepts without complaint. The added sentence cut the share to 2% (difference −41 points, 95% interval −59 to −22; p = 0.004). No good file was refused, but two thirds of right answers now came with a message. Of the planted mistakes, 43% were silent in type-checked Python and 40% in Blood, with no clear difference. One worked example caught 76% of the silent ones, but only 6 of the 53 subtle ones. Agents' checks caught 92% and 99% in two sets of runs. None of these checks exposed an error in the science of one of our own task sheets.

**Conclusions.** For small utilities like these, ask the program to stop on damage and to report what is odd. Then test it on one trusted example and ask an agent for checks of rare cases. Have someone who knows the science read the specification. The results come from ten tasks, one small model and mostly one run in each cell.

## 1. Introduction

When a program crashes, its user knows that something is wrong. When it finishes and gives a wrong answer, that answer can be published. In bioinformatics such errors are hard to see, because the right answer is often unknown. Software testing calls this the oracle problem \[1\]. Bioinformaticians have met it by checking relations between runs, first in small programs \[2\] and later in read aligners \[3\].

AI agents make the problem more pressing, because they write programs faster than anyone can read them. In a benchmark of biomedical tasks in R, a quarter of the agents' runs that finished without an error still gave a wrong result \[4\]. In a benchmark of bioinformatics pipelines, an agent missed deliberately corrupted input in 3 of 10 tasks, and in some others it noticed the damage and carried on \[5\]. Those studies ask whether the *agent* notices. We ask about the *program* it leaves behind, which will meet files that the agent never saw.

There are three places to act.

**The request.** Code from language models often lacks checks that people would include: in one study about a third of it was less robust than the human version, mostly because a condition was missing \[6\]. Asking may help. For security flaws, the reported gain from a prompt ranges from up to 56% fewer \[7\] to only about 4 percentage points \[8\]. We know of no such test for damaged scientific files.

**The language.** Stricter languages stop some mistakes before a program runs. Adding types would have caught an estimated 15% of bugs in public JavaScript projects \[9\]. Whether language matters to software quality overall is disputed \[10, 11\].

**Checks afterwards.** These include a worked example, property-based tests, which check stated rules on made-up input \[12, 13\], and a second version of the program to compare. Language models can write such tests, though not reliably \[14, 15\]. Separate versions tend to fail together more often than chance predicts \[16\], also when agents write them, often because the specification was unclear \[17\].

We asked:

1. When an agent writes a small program from a short request, where are the silent errors?
2. Does one more sentence in the request prevent them?
3. When a correct program acquires a small mistake, does a stricter language, a worked example or an agent's checks expose it?
4. What do all of these miss?

**How the study changed.** We did not start with these questions. The work began as a comparison of two languages, after we ported parts of Biopython \[18\], by way of its fork biop-ai, to Blood \[19\]. The language made no clear difference, and the later experiments followed from what the earlier ones showed. We report the most useful results first. Table 1 gives the true order.

## 2. Methods

**Table 1. The experiments, in the order in which they ran.** The letters are those used in the repository.

| | Experiment | Agents | Section |
|---|---|---|---|
| A | Planted mistakes: does the language stop them? | none | 3.3 |
| B | Agents write checks, given a list of properties | 20 | 3.5 |
| B2 | Agents write checks, given only the task | 20 | 3.5 |
| D | Pilot: agents write programs from short requests | 10 | 3.1 |
| E | The same requests, with and without one more sentence | 20 | 3.1, 3.2 |

*A trial with eight agents (C) was too easy to separate anything and is in the supplement, S1. All agents were Claude Haiku 5.5, a small model.*

### 2.1 Tasks

We defined ten command-line tasks: trimming and summarising reads, finding open reading frames, checking primers, searching proteins by local alignment, describing mutations, describing proteins, counting reads by barcode, counting codon usage, removing duplicate sequences, and cutting DNA with a restriction enzyme. Each has one small worked example with its input, command and right output.

Each task exists in two forms. The *task sheet* is a page of numbered requirements, including the input that must be refused. The *request* is a few sentences, as a scientist might write to a colleague. One reads: "My FASTA file is full of duplicates, some of them on the opposite strand. Give me the file without them, and tell me how many copies there were of each."

### 2.2 What a scientist would want

A bioinformatician, who is an author and had not written the task sheets, said in free text what a program should do in 34 situations, such as a file cut short, two records with one name, or an N in a barcode. The expert was not shown our rules for the purpose, but had seen earlier reports that gave away two of the answers. We used the answers to decide which tests were fair, and to judge our own task sheets.

### 2.3 Programs from short requests (experiments D and E)

In the pilot (D), ten agents each wrote one Python program from a request and its example, with biop-ai available. We had planned a larger study of second agents looking for the errors, to run only if at least 8 of the 10 programs gave a silent wrong answer on good input.

In experiment E, twenty new agents wrote the ten programs again: ten from the same requests, and ten from the same requests plus one sentence: "Stop if the file is damaged, and tell me about anything odd." The sentence does not say what counts as damaged or odd. The agents started in random order, both groups mixed. Each worked in a sandbox that did not hold the tests or the author's notes. The pilot's agents had seen some of those notes.

We ran each program on hidden tests whose answer followed from the request, the example or the expert:

- **Good files**, 88 tests.
- **Damaged files**, 82 tests, each resting on an answer from the expert. They have 23 kinds of damage, such as a read cut short, a repeated name, or a digit in a sequence. Several kinds recur in up to eight tasks.
- **Odd but real data**, 15 inputs where the expert would want to be told, such as a gene that runs off the end of a sequence.

A result was *silent* if the program finished with a wrong answer, or accepted a damaged file, and no message named the problem. A script scored what it could. An AI reader judged the other 86 results in random order, without being told the group, though the style of a message could give it away.

The main measure was the share of damaged-file tests that were silent. We compared it task by task, with an exact two-sided sign-flip test and a 95% *t* interval on the ten differences.

### 2.4 Planted mistakes (experiment A)

Each task sheet was written as a program once in Python and once in Blood 0.0.25, with the same functions doing the same steps and only the standard library. Blood's compiler checks types, ownership of memory, and which ways a function can fail; the running program stops on overflow and on positions out of range. The Python was version 3.12, with complete type hints checked by `mypy --strict`. All 20 programs passed all of 274 hidden tests, at least one for each requirement. For eight tasks we also compared our reference answers with Biopython's fork, BioBlood or parasail \[20\], and found no disagreement.

Planting small mistakes is a standard way to measure how well faults are detected \[21\]. In one study of real Java faults, 73% were coupled to mistakes of this sort \[22\]. A script made eight kinds by the same rules in both languages, such as `<` for `<=`, a number out by one, or a missing line. It chose places at random, and none was chosen or dropped by hand.

A planted mistake counted as *silent* if at least one hidden test finished normally with a wrong answer or accepted input that should be refused. Messages were not considered, so this is a broader meaning than in Section 2.3. Each kind of mistake was weighted equally. We resampled files to obtain 95% intervals. We decided in advance that an interval for Python minus Blood that included zero would count against Blood.

### 2.5 Checks (experiments B and B2)

Twenty agents, one for each program and language, received the correct program, its task sheet and example, six properties that must hold, and a page on testing tools. One property was: "A primer and its reverse complement have the same melting temperature, to within 0.02." Each wrote one command that checks them all. Twenty more had the same job without the list. This second set was designed after we knew the results of the first.

All were told that the program was correct and that mistakes would be planted later. So this measures how well agents can *guard* a program that works, not how well they find errors in one that may not.

We ran each command three times on the correct program, and once on every mistake that had been silent for that program: 227 in Python and 206 in Blood. The main measure was the share caught, with each program weighted equally.

### 2.6 Planning and records

The main measures and decision rules of each experiment were committed to version control before it ran. The dates come from our own computer, so no outside party can vouch for those of the early experiments. Experiment A was restarted once, before we looked at any result, because a slow script risked false timeouts.

These analyses were not planned: the worked example alone; how much each mistake breaks; *t* intervals and sign-flip tests for experiments A to B2; and, for experiment E, the kinds of damage, the library's reader, and all checks of robustness.

## 3. Results

### 3.1 Programs from short requests were right on good files and silent on damaged ones

In experiment E, the programs from the request alone were right on 87 of 88 tests of good files. The exception counted N in percent GC, and said so in its notes; the expert would leave N out, but called that a guess. In the pilot, one of ten programs was wrong on good files. Its table for the opposite strand had one wrong letter, so it cut in the wrong places for enzyme sites with certain ambiguous letters. It passed its worked example and the agent's own six tests. This was far below the 8 of 10 that our plan required, so the larger study did not go ahead.

Damaged files were different. In experiment E, 43% of these tests passed in silence, in nine of the ten programs. The pilot gave much the same on the same tests (41%).

**Silence followed the library's reader.** Nine of the ten programs read their sequences with `Bio.SeqIO.parse`. We tried each kind of damage on that function in Biopython 1.89. It rejects text before the first record and most broken FASTQ files, and no program was silent on any of these (0 of 28 tests). It accepts an empty file, a record with no sequence, a repeated name, and digits in a sequence. It also removes spaces inside a sequence without saying so. All 37 silent results were of kinds that it accepts, out of 49 such tests (Table 2). *This analysis was not planned.* The reader is not at fault: its job is to read many sorts of file, and an empty one may be valid. But a program that relies on it inherits its tolerance, and the user is not told.

**Table 2. Silent results by kind of damage, experiment E.** *Not planned. The other 15 kinds, 41 tests, were never silent in either group.*

| Kind of damage | Request alone | With the sentence |
|---|---|---|
| Space inside a sequence | 7 of 7 | 2 of 7 |
| Last record has no sequence | 6 of 7 | 0 of 7 |
| Same name twice | 6 of 7 | 0 of 7 |
| Digit in a sequence | 5 of 7 | 0 of 7 |
| Earlier record has no sequence | 5 of 7 | 0 of 7 |
| Empty file (not reads) | 4 of 8 | 0 of 8 |
| Empty file of reads | 2 of 2 | 0 of 2 |
| Read with no bases | 2 of 2 | 0 of 2 |

### 3.2 One sentence in the request removed most of the silence

![Damaged-file tests that passed in silence, by task](figure1.png)

**Figure 1.** Damaged-file tests that passed in silence, for each task, from the request alone and with one more sentence. One program for each point.

The share of damaged-file tests that passed in silence fell from 43.0% to 2.4%, averaged over tasks (difference −40.6 points, 95% interval −59.1 to −22.2; p = 0.004). Nine tasks improved, and one had nothing to improve.

**Table 3. What the sentence changed, experiment E.**

| | Request alone | With the sentence |
|---|---|---|
| Damaged-file tests silent | 37 of 82 | 2 of 82 |
| Damaged files refused | 35 of 82 | 69 of 82 |
| Odd but real inputs where the user was told | 6 of 15 | 14 of 15 |
| Good files wrongly refused | 0 of 88 | 0 of 88 |
| Good files, right answer with a message as well | 7 of 88 | 58 of 88 |

Both remaining failures were spaces inside a sequence. Both programs used the library's reader, which had already removed the space. With the sentence, only four programs of ten used that reader, against nine without; the others read the file themselves.

**The price was noise.** Two thirds of right answers came with a message. Some would help, such as a warning about an odd number of cysteines. Others would not, such as one that always prints the names of the two records. At least one was false: a program said that it counted certain reads as ambiguous when it rightly did not. We did not check every message. A user may learn to ignore them.

**How firm is this?** *None of these checks was planned.*

- The result stayed clear when any message counted as telling the user (p = 0.016) and when only stopping counted (p = 0.031). It was not clear when we took the first rule for the request alone and the stricter one for the sentence (35.2% against 14.9%, p = 0.125).
- For one task, describing mutations, the damaged files held two records where the program wants one. With the sentence, the program refused four of these files for that reason and did not name the damage. Without it, the program warned about the two records and went on, and we had scored two such results as silent. Counting the four refusals as silent gives 6.8% with the sentence (p = 0.008). Leaving the task out gives 44.1% and 2.6% (p = 0.008).
- Not everyone would call a space, a digit or a repeated name damage. Without these tests the shares are 31.8% and 0% (p = 0.008).
- The sentence names what we measured, and its author knew the tests. So a gain was expected. We did not know its size, or whether good files would be refused.
- No refusal in ten programs is compatible with a true rate of up to one program in four.

### 3.3 A stricter language made no clear difference

Of the planted mistakes, 43% were silent in Python with `mypy` and 40% in Blood, a difference of 3 points (95% interval −3 to 9). By our own criterion this counts against a clear advantage. It does not show that the languages are equal. Python without a type checker had 46%. Both tools stopped wrong names and missing lines. Neither could see that a comparison or a number was wrong: more than half of these mistakes were silent in either language (supplement, S2).

### 3.4 One worked example caught the obvious mistakes

We ran each altered program on its worked example and compared the output, with no agent involved. *This analysis was suggested by a reviewer.* It caught 330 of the 433 silent mistakes in the ten programs, or 76% with each program weighted equally (71 to 82%).

It caught the obvious ones (Table 4). Of the mistakes that broke more than half of our tests on good input, it caught 292 of 313. Of the 53 that broke a quarter or fewer, or only affected bad input, it caught 6. These subtle ones are the harder problem in practice, because a scientist is likely to notice when nearly every answer is wrong.

**Table 4. Silent mistakes caught, by how much each mistake breaks.** *Not planned. Both languages together.*

| The mistake breaks | Mistakes | One worked example | Agents with the list | Agents without the list |
|---|---|---|---|---|
| over half of the tests on good input | 313 | 292 | 289 | 313 |
| a quarter to a half | 67 | 32 | 66 | 65 |
| a quarter or fewer | 25 | 6 | 23 | 25 |
| none, only bad input is affected | 28 | 0 | 13 | 27 |

### 3.5 Agents' checks caught most of the rest

![Silent errors remaining after each kind of check](figure2.png)

**Figure 2.** Share of planted mistakes still giving a silent wrong answer in the ten programs: with the language's own checks; after comparing with one worked example; and after agents' checks, written with and without a list of properties. The last three are alternatives, not steps. The agents also had the example, and 19 of the 20 without the list used it. Not weighted.

The checks that agents wrote from the task sheet caught 92.0% of the silent mistakes with the list of properties and 98.9% without it. There were no false alarms in 120 runs on correct programs. Agents without the list also caught 52 of the 53 subtle mistakes. Many agents wrote a second version of the program and compared the two.

The list did not clearly help. Agents with it caught 6.9 points *fewer*. The interval we had planned excluded zero (−14.5 to −0.6), but it is known to be too narrow with ten programs, and the stricter test was not clear (p = 0.12). The gap was widest for mistakes that affect only bad input, where agents with the list caught 13 of 28 and those without caught 27. Few of our properties mentioned bad input. Details, and the comparison of languages, are in the supplement, S3.

### 3.6 What none of these checks exposed

**An error in the science.** Our task sheet for the restriction enzyme searched for the site on the forward strand only. That is right for sites that read the same on both strands. For others, such as BbvCI (`CCTCAGC`), the enzyme also cuts where the site is on the opposite strand, and our programs silently reported no cut. The task sheet, the reference, both programs and the hidden tests all agreed with each other. Our comparison with Biopython used four enzymes, all with symmetrical sites. None of the four agents that checked these programs remarked on it. An AI reviewer who was asked to judge the biology found it. In the pilot, an agent who had only the short request cut both strands without being asked.

**Rules that a scientist would not want.** The expert's answers matched our task sheets in 20 of 34 situations, differed in 10, and gave no clear verdict in 4. Agreement was complete on damaged files: stop, and say so. The differences were mostly about data that is odd but real, such as an unknown amino acid or a gene that runs off the end. Our sheets refused these, or handled them without comment. The expert wanted the program to do its best and tell the user. Every program, test and checking agent in experiments A to B2 had followed our rules.

**An error that was seen and not reported as one.** Python's `upper()` turns the letter `ß` into `SS`, so our shared Python reader accepts a protein file containing `ß` and reports two serines that are not there. Two agents noticed. Both had been told that the program was correct, so they recorded a known gap, and their checks still pass on the faulty program.

The other known faults are listed in `ERRATA.md`.

## 4. Discussion

We expected a strict language to prevent silent errors, and a list of properties to help agents find them. We found no clear support for either. What helped most cost least: one sentence in the request, and one worked example.

The programs' silence had an ordinary cause. A general-purpose reader accepts files that a careful scientist would question, and a program built on it says nothing. Nobody had asked it to. When asked, the same small model wrote the missing checks. This fits what others report, that code from language models lacks conditions more than it lacks method \[6\]. It is a larger gain than most reported for security \[7, 8\], perhaps because damage in a small text file is easier to recognise than a security flaw. We did not test why.

The two halves of the study complement each other. The sentence deals with bad *input*. It does nothing for a mistake in the *method*, where a trusted example catches what is obvious and further checks catch what is subtle. Neither helps when the specification itself is wrong. A compiler can tell that a program is consistent, and a test can tell that it agrees with the specification. Whether the specification is right must come from someone who knows the subject.

### What we suggest for small utilities like these

**When asking**

1. **Say what to do with bad files.** "Stop if the file is damaged, and tell me about anything odd." Expect more messages, and check that they are true.
2. **Give one worked example whose answer you trust.**

**When checking**

3. **Compare the output with the example.** It takes one command. A pass is not proof: ours missed 47 of 53 subtle mistakes.
4. **Try a damaged file yourself**: an empty one, a repeated name, a space inside a sequence. The library may accept it.
5. **Ask an agent for checks of rare cases and bad input**, and compare with established software on awkward cases, not only typical ones.
6. **Have someone who knows the science read the specification.**

We tested the sentence (1), the example (3) and agents' checks (5, in part). The others follow from the faults that we found, and are advice, not results.

### Limitations

- **Ten small, deterministic, single-file utilities are not bioinformatics.** There are no alignments in SAM format, variants, genome coordinates, joins between tables, statistics, random methods or large data. Many real silent errors arise in those.
- **One small model, and one run in each cell.** Only large effects could be seen. A larger model might check files without being asked, or a different sentence might do better or worse.
- **Our damage was simple and made by hand.** Kinds of damage recur across tasks, so the 82 tests are not 82 separate facts. That is why we compared tasks and not tests.
- **One author with an interest.** An AI model wrote the tasks, tests, programs, analysis and BioBlood, and read the unclear results. The one human expert is an author, answered 34 questions and did not read the full materials. Another expert might differ.
- **The worked examples were written by us**, and their answers came from the same reference as the hidden tests. In practice someone has to establish the right answer first, and a careless example would catch less.
- **In the experiments on checks, agents were told that the program was right**, and had an unusually complete specification. Whether they would find an error in a program that may be wrong is a different question, and a more useful one.
- **Planted mistakes are not real ones.** We counted only those that our hidden tests could see; 4% had no effect on any test. The programs did not use Blood's distinctive features.
- **The questions changed as we went.** Each experiment was planned before it ran, but the study as a whole was not.

## 5. Conclusion

Small programs that an AI agent wrote from a short request were nearly always right on good files, and often silent about damaged ones. One sentence in the request removed most of that silence, at the price of more messages. When we planted mistakes in correct programs, the language made no clear difference, one worked example exposed the obvious ones, and agents' checks exposed most of the subtle ones. An error in the specification passed all of these. It was found by asking whether the science was right.

## Availability

- BioBlood, with this study's plans, programs, tests, agents' work and analysis in the folder `study`: <https://github.com/BioAGI-org/bioblood>
- The supplement: [SUPPLEMENT.md](SUPPLEMENT.md)
- biop-ai: <https://github.com/BioAGI-org/biop-ai>

## Use of AI

Claude Opus 5.6 wrote BioBlood, the tasks, the matched programs, the tests, the properties, the analysis and this draft, and judged the unclear results in experiments D and E. Claude Haiku 5.5 agents wrote the checks in experiments B and B2 and the programs in the trial and in experiments D and E. Other Claude Opus 5.6 agents reviewed the drafts. Dan Bolser proposed the comparison of Blood and Python, including agents writing pipelines and formal verification, chose the direction at each stage, approved each experiment, and gave the expert answers in Section 2.2.

## References

1. Barr ET, Harman M, McMinn P, Shahbaz M, Yoo S. The oracle problem in software testing: a survey. *IEEE Transactions on Software Engineering* 2015; 41(5): 507–525. [doi:10.1109/TSE.2014.2372785](https://doi.org/10.1109/TSE.2014.2372785)
2. Chen TY, Ho JWK, Liu H, Xie X. An innovative approach for testing bioinformatics programs using metamorphic testing. *BMC Bioinformatics* 2009; 10: 24. [doi:10.1186/1471-2105-10-24](https://doi.org/10.1186/1471-2105-10-24)
3. Giannoulatou E, Park SH, Humphreys DT, Ho JWK. Verification and validation of bioinformatics software without a gold standard: a case study of BWA and Bowtie. *BMC Bioinformatics* 2014; 15(Suppl 16): S15. [doi:10.1186/1471-2105-15-S16-S15](https://doi.org/10.1186/1471-2105-15-S16-S15)
4. Piao X, Wang D, Yang Z, et al. RBioBench: an execution-based benchmark for biomedical R code generation. [arXiv:2612.02482](https://arxiv.org/abs/2612.02482), 2026.
5. Fa D, Culjak M, Pandza B, Cupic M. BioAgent Bench: an AI agent evaluation suite for bioinformatics. [arXiv:2601.21800](https://arxiv.org/abs/2601.21800), 2026.
6. Li Z, Liu M, Li A, He K, Wang Y, Peng X, Zheng Z. A preliminary study on the robustness of code generation by large language models. [arXiv:2503.20197](https://arxiv.org/abs/2503.20197), 2025.
7. Bruni M, Gabrielli F, Ghafari M, Kropp M. Benchmarking prompt engineering techniques for secure code generation with GPT models. [arXiv:2502.06039](https://arxiv.org/abs/2502.06039), 2025.
8. Blain D, Noiseux M. Broken by default: a formal verification study of security vulnerabilities in AI-generated code. [arXiv:2604.05292](https://arxiv.org/abs/2604.05292), 2026.
9. Gao Z, Bird C, Barr ET. To type or not to type: quantifying detectable bugs in JavaScript. *ICSE* 2017: 758–769. [doi:10.1109/ICSE.2017.75](https://doi.org/10.1109/ICSE.2017.75)
10. Ray B, Posnett D, Filkov V, Devanbu P. A large scale study of programming languages and code quality in GitHub. *FSE* 2014: 155–165. [doi:10.1145/2635868.2635922](https://doi.org/10.1145/2635868.2635922)
11. Berger ED, Hollenbeck C, Maj P, Vitek O, Vitek J. On the impact of programming languages on code quality: a reproduction study. *ACM Transactions on Programming Languages and Systems* 2019; 41(4): 1–24. [doi:10.1145/3340571](https://doi.org/10.1145/3340571). The original authors' reply is [arXiv:1911.07393](https://arxiv.org/abs/1911.07393).
12. Claessen K, Hughes J. QuickCheck: a lightweight tool for random testing of Haskell programs. *ACM SIGPLAN Notices* 2000; 35(9): 268–279. [doi:10.1145/357766.351266](https://doi.org/10.1145/357766.351266)
13. MacIver DR, Hatfield-Dodds Z, et al. Hypothesis: a new approach to property-based testing. *Journal of Open Source Software* 2019; 4(43): 1891. [doi:10.21105/joss.01891](https://doi.org/10.21105/joss.01891)
14. Vikram V, Lemieux C, Sunshine J, Padhye R. Can large language models write good property-based tests? [arXiv:2307.04346](https://arxiv.org/abs/2307.04346), 2023.
15. Jing L, Wang X, Zhang L, Du SS. PBT-Bench: benchmarking AI agents on property-based testing. [arXiv:2605.15229](https://arxiv.org/abs/2605.15229), 2026.
16. Knight JC, Leveson NG. An experimental evaluation of the assumption of independence in multiversion programming. *IEEE Transactions on Software Engineering* 1986; SE-12(1): 96–109. [doi:10.1109/TSE.1986.6312924](https://doi.org/10.1109/TSE.1986.6312924)
17. Ron J, Baudry B, Monperrus M. N-version programming with coding agents. [arXiv:2606.20158](https://arxiv.org/abs/2606.20158), 2026.
18. Cock PJA, Antao T, Chang JT, et al. Biopython: freely available Python tools for computational molecular biology and bioinformatics. *Bioinformatics* 2009; 25(11): 1422–1423. [doi:10.1093/bioinformatics/btp163](https://doi.org/10.1093/bioinformatics/btp163)
19. Anomaly. The Blood programming language, version 0.0.25. 2026. <https://github.com/anomalyco/blood>
20. Daily J. Parasail: SIMD C library for global, semi-global, and local pairwise sequence alignments. *BMC Bioinformatics* 2016; 17: 81. [doi:10.1186/s12859-016-0930-z](https://doi.org/10.1186/s12859-016-0930-z)
21. Jia Y, Harman M. An analysis and survey of the development of mutation testing. *IEEE Transactions on Software Engineering* 2011; 37(5): 649–678. [doi:10.1109/TSE.2010.62](https://doi.org/10.1109/TSE.2010.62)
22. Just R, Jalali D, Inozemtseva L, Ernst MD, Holmes R, Fraser G. Are mutants a valid substitute for real faults in software testing? *FSE* 2014: 654–665. [doi:10.1145/2635868.2635929](https://doi.org/10.1145/2635868.2635929)
