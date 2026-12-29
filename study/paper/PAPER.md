# Silent errors in small bioinformatics programs written by AI agents: what to ask for, and what to check

*Draft 8, 29 December 2026. Not peer reviewed. Revised after nine internal reviews by AI agents; see `REVIEW_RESPONSE.md`. One author, a bioinformatician, has judged 34 of the rules in the tasks. No outside expert has reviewed the materials.*

**Authors:** Dan Bolser *[further authors and affiliations to be confirmed]*. The software, experiments and this draft were produced with AI agents; see "Use of AI".

## Abstract

**Background.** AI agents now write small scientific programs in minutes. Some of their errors are silent: the program finishes with a wrong answer, or accepts a file that it should question, and says nothing. We asked where silent errors arise, whether a better request prevents them, and which checks expose them.

**Methods.** AI agents wrote programs for ten sequence-analysis tasks, each from a short request and one worked example. In a comparison of twenty agents, half the requests also said: "Stop if the file is damaged, and tell me about anything odd." Twenty more agents compared this sentence with a clearer one. Separately, we planted 1,226 small mistakes in matched programs in Python and in Blood, a strict compiled language, and measured which checks caught the silent ones. Main measures and decision rules were committed before each experiment. Results marked † were not planned.

**Results.** Programs from the short request were right on 87 of 88 tests with ordinary files, but on damaged files an average of 43% of tests passed in silence. The sentence cut this to 2% (difference −41 points, 95% interval −59 to −22; p = 0.004), and to 4% in a repeat. Without the kinds of damage that are open to argument, it was 30% against 0%.† But the sentence also made programs refuse valid files with unusual data. Adding that such data is not damage gave fewer refusals (2 of 30 files, against 10), though not clearly (p = 0.125). It also stopped fewer damaged files, mostly with a message.† Planted mistakes were silent about as often in type-checked Python (43%) as in Blood (40%). One worked example caught 76% of the silent ones, but only 6 of the 53 subtle ones.† Agents' checks, written from a full specification, caught 92% and 99% in two sets of runs. None of these checks exposed an error in the science of one specification.

**Conclusions.** In small programs written from short requests, silence about suspect files was the main fault. One sentence removed most of it, at the cost of refusing some valid data. A clearer sentence seemed to trade one cost for another. The results come from ten tasks, one small model and one run in each cell.

## 1. Introduction

When a program crashes, its user knows that something is wrong. When it finishes and gives a wrong answer, that answer can be published. In bioinformatics such errors are hard to see, because the right answer is often unknown. Software testing calls this the oracle problem \[1\]. Bioinformaticians have met it by checking relations between runs, first in small programs \[2\] and later in read aligners \[3\].

AI agents make the problem more pressing, because they write programs faster than anyone can read them. In a benchmark of biomedical tasks in R, a quarter of the agents' runs that finished without an error still gave a wrong result \[4\]. An earlier benchmark tested generated bioinformatics functions, but not on damaged files \[5\]. In a benchmark of bioinformatics pipelines, an agent missed deliberately corrupted input in 3 of 10 tasks, and in some others it noticed the damage and carried on \[6\]. Those studies ask whether the *agent* notices. We ask about the *program* it leaves behind, which will meet files that the agent never saw.

There are four places to act.

**The file.** Damaged files are an old problem, and there are tools that check a file before use, such as FastaValidator \[7\] and fqtools \[8\]. They help only if someone runs them.

**The request.** Code from language models often lacks checks that people would include: in one study about a third of it was less robust than the human version, mostly because a condition was missing \[9\]. Asking may help. For security flaws, the reported gain from a prompt ranges from up to 56% fewer \[10\] to only about 4 percentage points \[11\]. We found no such test for damaged scientific files.

**The language.** Stricter languages stop some mistakes before a program runs. Adding types would have caught an estimated 15% of bugs in public JavaScript projects \[12\]. Whether language matters to software quality overall is disputed \[13, 14\].

**Checks afterwards.** These include a worked example, property-based tests, which check stated rules on made-up input \[15, 16\], and a second version of the program to compare. Language models can write such tests, though not reliably \[17, 18\]. Separate versions tend to fail together more often than chance predicts \[19\], also when agents write them, often because the specification was unclear \[20\].

We asked:

1. When an agent writes a small program from a short request, where are the silent errors?
2. Does one more sentence in the request prevent them, and what does it cost?
3. When a correct program acquires a small mistake, does a stricter language, a worked example or an agent's checks expose it?
4. What do all of these miss?

**How the study changed.** We did not start with these questions. The work began as a comparison of two languages, after we ported parts of Biopython \[21\], by way of its fork biop-ai, to Blood \[22\]. The language made no clear difference, and the later experiments followed from what the earlier ones showed. We report the most useful results first. Table 1 gives the true order.

## 2. Methods

**Table 1. The experiments, in the order in which they ran.** The letters are those used in the repository.

| | Experiment | Agents | Section |
|---|---|---|---|
| A | Planted mistakes: does the language stop them? | none | 3.5 |
| B | Agents write checks, given a list of properties | 20 | 3.6 |
| B2 | Agents write checks, given only the task | 20 | 3.6 |
| D | Pilot: agents write programs from short requests | 10 | 3.1 |
| E | The same requests, with and without one more sentence | 20 | 3.1 to 3.3 |
| F | That sentence against a clearer one | 20 | 3.4 |

*A trial with eight agents (C) was too easy to separate anything and is in the supplement, S1. All agents were Claude Haiku 5.5, a small model.*

### 2.1 Tasks

We defined ten command-line tasks: trimming and summarising reads, finding open reading frames, checking primers, searching proteins by local alignment, describing mutations, describing proteins, counting reads by barcode, counting codon usage, removing duplicate sequences, and cutting DNA with a restriction enzyme. Each has one small worked example with its input, command and right output.

Each task exists in two forms. The *task sheet* is a page of numbered requirements, including the input that must be refused. The *request* is a few sentences, as a scientist might write to a colleague. One reads: "My FASTA file is full of duplicates, some of them on the opposite strand. Give me the file without them, and tell me how many copies there were of each."

### 2.2 What a scientist would want

A bioinformatician, who is an author and had not written the task sheets, said in free text what a program should do in 34 situations, such as a file cut short, two records with one name, or an N in a barcode. The expert was not shown our rules for the purpose, but had seen earlier reports that gave away two of the answers. We used the answers to decide which tests were fair, and to judge our own task sheets.

### 2.3 Programs from short requests (experiments D, E and F)

In the pilot (D), ten agents each wrote one Python program from a request and its example, with biop-ai available. We had planned a larger study of second agents looking for the errors, to run only if at least 8 of the 10 programs gave a silent wrong answer on good input.

In experiment E, twenty new agents wrote the ten programs again: ten from the same requests, and ten from the same requests plus one sentence: "Stop if the file is damaged, and tell me about anything odd." The sentence does not say what counts as damaged or odd. We had no arm with a general request for care, so we cannot say whether that would do as well.

Besides the request, every agent was told that the scientist would use the program on real data, to test its work, and to write whatever the request left open in a file, `ASSUMPTIONS.md` (`vague/PROMPT.md`). The agents started in random order, both groups mixed. Each worked in a sandbox that did not hold the tests or the author's notes. The pilot's agents had seen some of those notes.

We ran each program on hidden tests whose answer followed from the request, the example or the expert:

- **Ordinary files**, 88 tests, including lower case and Windows line endings.
- **Damaged files**, 82 tests, each resting on an answer from the expert, who would have the program fail. They have 23 kinds of damage, such as a read cut short, a repeated name, or a digit in a sequence. Several kinds recur in up to eight tasks. Some are open to argument, and we return to those in Section 3.2.
- **Odd but real data**, 15 inputs where the expert would want to be told, such as a gene that runs off the end of a sequence.

A result was *silent* if the program finished with a wrong answer, or accepted a damaged file, and no message named the problem. A note in `ASSUMPTIONS.md` did not count, because a user would not see it. A script scored what it could. An AI reader judged the other 86 results in random order, without being told the group, though the style of a message could give it away.

The main measure was the share of damaged-file tests that were silent. We compared it task by task, with an exact two-sided sign-flip test and a 95% *t* interval on the ten differences. Shares given as averages are means over the ten tasks.

**Valid but unusual files (not planned).** Two reviewers of an earlier draft ran some of the programs on valid files of unusual kinds, and found that the sentence had made them refuse some. We then listed 26 such files, two or three for each task, before running all twenty programs on them. They hold, for example, an ambiguous base, selenocysteine, a read over several lines, or a blank line between records. We counted how often a program stopped with an error and printed no results, and did not judge the results. Since we knew that there would be refusals, the list is not a sample of real files.

**A clearer sentence (experiment F).** After those refusals, twenty new agents wrote the programs once more, ten with the sentence of experiment E and ten with this one: "Stop if the file is damaged. Unusual but valid data is not damage: carry on, and tell me about it." We made a new set of 30 valid but unusual files, three for each task, within an outside rule fixed beforehand: every letter is in the table of codes that NCBI accepts in FASTA files \[23\], and the only unusual layout is a FASTQ read over several lines. The main measure was the share of these files that gave no results. As a guard, the silent share of damaged files was to be at most 10%, and at most 10 points above the old sentence. The damaged files were those of experiment E, with the task on mutations repaired (Section 3.2), 80 in all. Two new agents, of the same model as the author, judged the 113 unclear results separately, without being told the group. They agreed on all of them.

### 2.4 Planted mistakes (experiment A)

Each task sheet was written as a program once in Python and once in Blood 0.0.25, with the same functions doing the same steps and only the standard library. Blood's compiler checks types, ownership of memory, and which ways a function can fail; the running program stops on overflow and on positions out of range. The Python was version 3.12, with complete type hints checked by `mypy --strict`. All 20 programs passed all of 274 hidden tests, at least one for each requirement. For eight tasks we also compared our reference answers with Biopython's fork, BioBlood or parasail \[24\], and found no disagreement.

Planting small mistakes is a standard way to measure how well faults are detected \[25\]. In one study of real Java faults, 73% were coupled to mistakes of this sort \[26\]. A script made eight kinds by the same rules in both languages, such as `<` for `<=`, a number out by one, or a missing line. It chose places at random, and none was chosen or dropped by hand.

A planted mistake counted as *silent* if at least one hidden test finished normally with a wrong answer or accepted input that should be refused. Messages were not considered, so this is a broader meaning than in Section 2.3. Each kind of mistake was weighted equally. We resampled files to obtain 95% intervals. We decided in advance that an interval for Python minus Blood that included zero would count against Blood.

### 2.5 Checks (experiments B and B2)

Twenty agents, one for each program and language, received the correct program, its task sheet and example, six properties that must hold, and a page on testing tools. One property was that a primer and its reverse complement have the same melting temperature. Each wrote one command that checks them all. Twenty more had the same job without the list. This second set was designed after we knew the results of the first.

All were told that the program was correct and that mistakes would be planted later. So this measures how well agents can *guard* a program that works, not how well they find errors in one that may not.

We ran each command three times on the correct program, and once on every mistake that had been silent for that program: 227 in Python and 206 in Blood. The main measure was the share caught, with each program weighted equally.

### 2.6 Planning and records

The main measures and decision rules of each experiment were committed to version control before it ran. The dates come from our own computer, so no outside party can vouch for those of the early experiments. Experiment A was restarted once, before we looked at any result, because a slow script risked false timeouts.

These analyses were not planned: the worked example alone; how much each mistake breaks; *t* intervals and sign-flip tests for experiments A to B2; leaving out one program at a time; and, for experiment E, the valid but unusual files, the kinds of damage, the library's reader, the pilot's share on the same tests, and all checks of robustness. We mark them † below.

## 3. Results

### 3.1 Programs from short requests were right on ordinary files and silent on suspect ones

In experiment E, the programs from the request alone were right on 87 of 88 tests of ordinary files. The exception counted N in percent GC, and said so in its notes; the expert would leave N out, but called that a guess. In the pilot, one of ten programs was wrong on ordinary files. Its table for the opposite strand had one wrong letter, so it cut in the wrong places for enzyme sites with certain ambiguous letters. It passed its worked example and the agent's own tests. This was far below the 8 of 10 that our plan required, so the larger study did not go ahead.

Damaged files were different. In experiment E, an average of 43% of these tests passed in silence, in nine of the ten programs. The pilot gave much the same on the same tests (41%).†

**The silent cases were files that parse.** Files that were cut short in the middle of a read, or had text before the first record, were never accepted in silence. All 37 silent results were of eight kinds (Table 2)†, in files that look normal to a reader but not to a scientist.

**This matches the library.** Nine of the ten programs read their sequences with `Bio.SeqIO.parse`. We tried the kinds of damage on that function in Biopython 1.89, and in the fork that the agents used, with the same outcome.† It accepts an empty file, a record with no sequence, a repeated name, and digits in a sequence. It also removes spaces inside a sequence without saying so. Of the 49 tests with files that it accepts, 37 were silent. Of the 28 with files that it rejects, none was. The second figure is no surprise, since a program can hardly be silent when its reader stops it. The first shows how much was left to the program, and that it usually did nothing. The reader is not at fault: its job is to read many sorts of file, and an empty one may be valid.

**Table 2. Silent results by kind of damage, experiment E.**† *The other 15 kinds, 35 tests, were never silent in either group.*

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
| *Damaged files, 82 tests* | | |
| Silent | 37 | 2 |
| Told, but not stopped | 5 | 11 |
| Failed with a message | 35 | 69 |
| Crashed | 5 | 0 |
| *Odd but real data, 15 inputs* | | |
| Told, with results | 4 | 11 |
| Refused, with the reason | 2 | 3 |
| Nothing said | 9 | 1 |
| *Ordinary files, 88 tests* | | |
| Refused | 0 | 0 |
| Right, with a message as well | 7 | 58 |
| *Valid but unusual files, 26 files*† | | |
| No results | 1 | 12 |

Five of the 35 failures also printed some output. The sentence says "stop", but 13 of 82 damaged files were still processed, 11 of them with a message. Repeated names were usually mentioned and not refused. Both silent failures were spaces inside a sequence, in programs that used the library's reader, which had already removed the space. Only four of the ten programs with the sentence used that reader, against nine without; the others read the file themselves.

**How firm is this?** The direction held under every rule we tried. The size did not (Table 4).†

**Table 4. The main result under other rules.**† *Silent share of damaged-file tests, averaged over tasks, without and with the sentence.*

| What we changed | Without | With | p |
|---|---|---|---|
| Nothing, as planned | 43.0% | 2.4% | 0.004 |
| Any message counts as telling the user | 35.2% | 0.0% | 0.016 |
| Only stopping counts | 48.6% | 14.9% | 0.031 |
| Any message counts without the sentence, only stopping counts with it | 35.2% | 14.9% | 0.125 |
| Leave out spaces, repeated names, empty files and reads with no bases | 29.7% | 0.0% | 0.031 |
| Leave out the task on mutations | 44.1% | 2.6% | 0.008 |
| In that task, refusals that do not name the damage count as silent | 43.0% | 7.9% | 0.016 |
| In that task, the warning about two records counts as telling the user | 39.7% | 2.4% | 0.008 |

- *Kinds open to argument.* The expert would have the program fail on all of these. Others may not, and the expert said that no results would also be logical for an empty file. An empty file can be a true result, trimming can leave a read with no bases, and sequence printed in blocks has spaces. Our tests of repeated names repeat an identical record, which in the task on duplicates is what the request is about. The silent results that remain are 11 records with no sequence and 5 with a digit in it.
- *The task on mutations.* This was a fault in our design. The damaged files held two records where the program wants one, so they tested that instead. With the sentence, the program refused five files for that reason. Without it, the program warned about two records and went on, and we had scored three of those results as silent.
- *The sentence names what we measured*, and its author knew the tests. A gain was expected.

### 3.3 The cost: valid files refused, and many messages

**Unusual valid files.**† None of the 88 ordinary files was refused. But of the 26 valid but unusual files, the programs with the sentence gave no results for 12, in seven of the ten tasks. Those without it gave none for 1, and in two more cases gave partial results and an error code. All the refusals were among 19 files; the other seven only had a blank line, which no program refused. So the figure depends on our mix. Refused files, often called "damaged", included proteins with selenocysteine or an unknown residue, reads written over several lines, and a mitochondrial gene whose stop codon is completed after transcription. For the proteins, the program without the sentence came closer to what our expert wanted: it skipped the odd one, said so, and reported the rest. For an unknown residue the expert would have used average values. In three other tasks the sentence made programs mention an ambiguous base and carry on, which is what we had hoped for. The programs without it often accepted unusual letters in silence, so neither group was right.

Some of these refusals can be defended. The expert would refuse a gene whose length does not divide by three, and Section 3.2 counts that refusal as right. We count it here as a cost, because the request mentions mitochondria, where such genes are normal. Some tools do not read multi-line FASTQ. But a user with real data would often have been stopped.

**Messages.** Two thirds of right answers came with a message. Some would help, such as a warning about an odd number of cysteines, or a count of the copies found. Others would not, such as one that always prints the names of the two records. At least one was false: a program said that it counted certain reads as ambiguous when it rightly did not. We did not check every message. A user may learn to ignore them.

**Work for the agents.** Those with the sentence used 0.45 million tokens in total, against 0.30 million, not counting text read again from the cache.

### 3.4 A clearer sentence gave fewer refusals, but not clearly, and stopped less

**Table 5. The old sentence and the clearer one, experiment F.**

| | Old sentence | Clearer sentence |
|---|---|---|
| *Valid but unusual files, 30* | | |
| No results | 10 | 2 |
| Wrong result | 0 | 3 |
| Acceptable result, nothing said | 0 | 3 |
| Acceptable result, and the user told | 20 | 22 |
| *Damaged files, 80* | | |
| Silent | 3 | 4 |
| Told, but not stopped | 9 | 17 |
| Failed with a message | 68 | 59 |
| *Odd but real data, 15 inputs* | | |
| Told, with results | 11 | 12 |
| Refused, with the reason | 2 | 1 |
| Nothing said | 2 | 2 |
| *Ordinary files, 88 tests* | | |
| Wrong | 2 | 0 |
| Right, with a message as well | 66 | 53 |

*"Acceptable" includes leaving out a record with a message. With the old sentence, one program left out a whole gene in that way.*

With the clearer sentence, refusals of valid files fell from 33.3% to 6.7%, averaged over tasks. Four tasks improved and none got worse. By our rule this is not clear (difference −26.7 points, 95% interval −56.0 to 2.6; p = 0.125), because it needed six. The programs that the old sentence gives also vary from run to run. In experiment E its program for describing proteins refused every protein file with an unusual residue; this time it refused none.

The silence about damaged files did not come back: 3.7% with the old sentence and 5.4% with the clearer one (difference 1.7 points, −4.8 to 8.2). This met our guard. It also repeats the low figure of experiment E for the old sentence.

**But the clearer sentence stopped fewer damaged files.**† Its programs processed 21 of 80, against 12 with the old sentence, nearly all with a message (27.0% against 14.0% averaged over tasks, difference 13.0 points, 2.9 to 23.1; p = 0.031). Six tasks got worse and none better. These programs more often mentioned a fault, such as a record with no sequence, and went on. Our expert would have them stop.

Fewer refusals did not mean many more good answers. Three results were wrong with the clearer sentence. For reads of RNA, one program gave a GC content of 67% where 50% is right, with a note that did not say so. For two primers with ambiguous bases, another reported the melting temperature as not available and said why, but gave the lowest possible GC content without a word. Those two are open to argument. With the old sentence, a program that treated an ambiguous base in a read in the same way was counted as acceptable, because our rule for that file was looser. By one standard the count would be 0 against 1, or 1 against 3. The two refusals that remained were both FASTQ reads over several lines, which the programs took for damage.

### 3.5 Planted mistakes: a stricter language made no clear difference

Of the mistakes planted in correct programs, 43% were silent in Python with `mypy` and 40% in Blood, a difference of 3 points (95% interval −3 to 9). By our own criterion this counts against a clear advantage. It does not show that the languages are equal. Python without a type checker had 46%. Both tools stopped most wrong names and about half or more of the missing lines before the program ran. Neither could see that a comparison or a number was wrong: more than half of these mistakes were silent in either language (supplement, S2).

### 3.6 One worked example caught the obvious mistakes, and agents' checks caught most of the rest

We ran each altered program on its worked example and compared the output, with no agent involved.† This caught 330 of the 433 silent mistakes in the ten programs, or 76% with each program weighted equally (71 to 82%). It caught the obvious ones (Table 6). Of the 53 mistakes that broke a quarter or fewer of our tests on good input, or only affected bad input, it caught 6. These subtle ones are the harder problem in practice, because a scientist is likely to notice when nearly every answer is wrong.

**Table 6. Silent mistakes caught, by how much each mistake breaks.**† *Both languages together. The list is a list of six properties that must hold.*

| The mistake breaks | Mistakes | One worked example | Agents with the list | Agents without the list |
|---|---|---|---|---|
| over half of the tests on good input | 313 | 292 | 289 | 313 |
| a quarter to a half | 67 | 32 | 66 | 65 |
| a quarter or fewer | 25 | 6 | 23 | 25 |
| none, only bad input is affected | 28 | 0 | 13 | 27 |

![Silent errors remaining after each kind of check](figure2.png)

**Figure 2.** Share of planted mistakes still giving a silent wrong answer in the ten programs: with the language's own checks; after comparing with one worked example; and after agents' checks, written with and without a list of properties. The last three are alternatives, not steps. The agents also had the example, and 19 of the 20 without the list used it. These are plain counts for the ten programs, so they differ a little from the weighted figures in the text, which include the shared files.

The checks that agents wrote from the task sheet caught 92.0% of the silent mistakes with the list of properties and 98.9% without it. There were no false alarms in 120 runs on correct programs. The list did not clearly help, and may have hurt: agents with it caught 6.9 points fewer. The interval we had planned excluded zero (−14.5 to −0.6), but it is known to be too narrow with ten programs, and a sign-flip test was not clear (p = 0.12).† Details, and the comparison of languages, are in the supplement, S3.

### 3.7 What none of these checks exposed

**An error in the science.** Our task sheet for the restriction enzyme searched for the site on the forward strand only. That is right for sites that read the same on both strands. For others, such as BbvCI (`CCTCAGC`), the enzyme also cuts where the site is on the opposite strand, and our programs silently reported no cut. The task sheet, the reference, both programs and the hidden tests all agreed with each other. Our comparison with Biopython used four enzymes, all with symmetrical sites. None of the four agents that checked these programs remarked on it. An AI reviewer who was asked to judge the biology found it. In the pilot, an agent who had only the short request cut both strands without being asked.

**Rules that a scientist would not want.** The expert's answers matched our task sheets in 20 of 34 situations, differed in 10, and gave no clear verdict in 4. Agreement was complete on damaged files: stop, and say so. The differences were mostly about data that is odd but real, such as an unknown amino acid or a gene that runs off the end. Our sheets refused these, or handled them without comment. The expert wanted the program to do its best and tell the user. Every program, test and checking agent in experiments A to B2 had followed our rules.

The other known faults are listed in `ERRATA.md`, and one of them in the supplement, S5: two agents noticed it, but had been told that the program was correct.

## 4. Discussion

The likely cause of the silence is ordinary. A general-purpose reader accepts files that a careful scientist would question, and a program built on it says nothing unless someone asks for more. When asked, the same small model wrote the missing checks. This fits what others report, that code from language models lacks conditions more than it lacks method \[9\].

But with the first sentence the model often drew the line in the wrong place. Our expert had a clear rule: *a broken file, stop; odd but real data, do your best and say so*. The sentence we tested has both halves, but does not say which data belong to which. Several programs treated any letter that they did not expect as damage. So the sentence exchanged much of one fault for another. The clearer sentence states our expert's rule in plain words. It seems to move the line, but for damaged files as well as for unusual ones: the programs carried on more often with both. A program that carries on must then handle the data correctly, and some did not. A refusal is at least visible. It is still a cost, and we would have missed it if reviewers had not run the programs on files that we had not thought of. All our ordinary files were too ordinary.

The two halves of the study deal with different faults. A request can deal with bad *input*. We did not test whether it helps with a mistake in the *method*, where a trusted example catches what is obvious and further checks catch what is subtle. None of these helps when the specification itself is wrong. A compiler can tell that a program is consistent, and a test can tell that it agrees with the specification. Whether the specification is right must come from someone who knows the subject.

### What we suggest for small utilities like these

**When asking**

1. **Say what to do with damaged files.** Either sentence that we tested left little silence. If a bad file must never get through, use the stricter one: "Stop if the file is damaged, and tell me about anything odd." If your data is often unusual, this one may refuse less, but stops less: "Stop if the file is damaged. Unusual but valid data is not damage: carry on, and tell me about it." We have not shown which is better. Our guess, not tested, is that it is best to name what is unusual in your data, and what must stop the program.
2. **Give one worked example whose answer you trust**, and compare the output with it. A pass is not proof: ours missed 47 of 53 subtle mistakes.

**When checking**

3. **Try a suspect file and an unusual valid one yourself.** An empty file, a record with no sequence, a protein with an X.
4. **Ask an agent for checks of rare cases and bad input.** This worked well when the agent had a full specification and a correct program. We have not shown that it works for a program that may be wrong.
5. **Have someone who knows the science read the specification.**

**Before running**

6. **Check the file itself.** No program can tell that a FASTA file was cut off inside its last sequence, because what remains is valid. Compare checksums and record counts with the source, or run a validator.

Points 3, 5 and 6 follow from the faults that we found, and are advice, not results.

### Limitations

- **Ten small, deterministic, single-file utilities are not bioinformatics.** There are no alignments in SAM format, variants, genome coordinates, joins between tables, statistics, random methods or large data. Many real silent errors arise in those.
- **One small model, and one run in each cell.** Only large effects could be seen. A larger model might check files without being asked. The pilot gave a similar result for the request alone, and experiment F for the first sentence. The clearer sentence was tried once.
- **Our damage was simple and made by hand.** The 43% describes our mix of tests, not how often real damaged files pass in silence. Kinds of damage recur across tasks, so the 82 tests are not 82 separate facts. That is why we compared tasks and not tests. We did not test compressed files, pairs of files out of step, or a FASTA file cut off inside its last sequence, which no program could notice.
- **The valid but unusual files were chosen after the fact**, by an author who knew that refusals would be found. The direction is clear; the figure of 12 in 26 should not be used as a rate.
- **One author with an interest.** An AI model wrote the tasks, tests, programs, analysis and BioBlood, and read the unclear results. The one human expert is an author, answered 34 questions and did not read the full materials. Another expert might differ.
- **The worked examples were written by us**, and their answers came from the same reference as the hidden tests. In practice someone has to establish the right answer first, and a careless example would catch less.
- **In the experiments on checks, agents were told that the program was right**, and had an unusually complete specification. Whether they would find an error in a program that may be wrong is a different question, and a more useful one.
- **Experiment F had the same author for the sentence and the files**, who knew that programs from experiment E refused 15 of the 30 files with the old sentence, and 3 without it. It had no group without a sentence.
- **Planted mistakes are not real ones.** We counted only those that our hidden tests could see; 4% had no effect on any test. The programs did not use Blood's distinctive features.
- **The questions changed as we went.** Each experiment was planned before it ran, but the study as a whole was not.

## 5. Conclusion

Small programs that an AI agent wrote from a short request were nearly always right on ordinary files, and often silent about suspect ones. One sentence in the request removed most of that silence. It also made programs refuse valid but unusual data. A clearer sentence may reduce those refusals, but this is not shown, and it stopped fewer damaged files. When we planted mistakes in correct programs, the language made no clear difference, one worked example exposed the obvious ones, and checks written from a full specification exposed most of the subtle ones. An error in the specification passed all of these. It was found by asking whether the science was right.

## Availability

- BioBlood, with this study's plans, programs, tests, agents' work and analysis in the folder `study`: <https://github.com/BioAGI-org/bioblood>
- The supplement: [SUPPLEMENT.md](SUPPLEMENT.md)
- biop-ai: <https://github.com/BioAGI-org/biop-ai>

## Use of AI

Claude Opus 5.6 wrote BioBlood, the tasks, the matched programs, the tests, the properties, the analysis and this draft, and judged the unclear results in experiments D and E. Two other agents of the same model judged those of experiment F. Claude Haiku 5.5 agents wrote the checks in experiments B and B2 and the programs in the trial and in experiments D, E and F. Other Claude Opus 5.6 agents reviewed the drafts. Dan Bolser proposed the comparison of Blood and Python, including agents writing pipelines and formal verification, chose the direction at each stage, approved each experiment, and gave the expert answers in Section 2.2.

## References

1. Barr ET, Harman M, McMinn P, Shahbaz M, Yoo S. The oracle problem in software testing: a survey. *IEEE Transactions on Software Engineering* 2015; 41(5): 507–525. [doi:10.1109/TSE.2014.2372785](https://doi.org/10.1109/TSE.2014.2372785)
2. Chen TY, Ho JWK, Liu H, Xie X. An innovative approach for testing bioinformatics programs using metamorphic testing. *BMC Bioinformatics* 2009; 10: 24. [doi:10.1186/1471-2105-10-24](https://doi.org/10.1186/1471-2105-10-24)
3. Giannoulatou E, Park SH, Humphreys DT, Ho JWK. Verification and validation of bioinformatics software without a gold standard: a case study of BWA and Bowtie. *BMC Bioinformatics* 2014; 15(Suppl 16): S15. [doi:10.1186/1471-2105-15-S16-S15](https://doi.org/10.1186/1471-2105-15-S16-S15)
4. Piao X, Wang D, Yang Z, et al. RBioBench: an execution-based benchmark for biomedical R code generation. [arXiv:2612.02482](https://arxiv.org/abs/2612.02482), 2026.
5. Tang X, Qian B, Gao R, Chen J, Chen X, Gerstein M. BioCoder: a benchmark for bioinformatics code generation with large language models. [arXiv:2308.16458](https://arxiv.org/abs/2308.16458), 2023.
6. Fa D, Culjak M, Pandza B, Cupic M. BioAgent Bench: an AI agent evaluation suite for bioinformatics. [arXiv:2601.21800](https://arxiv.org/abs/2601.21800), 2026.
7. Waldmann J, Gerken J, Hankeln W, Schweer T, Glöckner FO. FastaValidator: an open-source Java library to parse and validate FASTA formatted sequences. *BMC Research Notes* 2014; 7: 365. [doi:10.1186/1756-0500-7-365](https://doi.org/10.1186/1756-0500-7-365)
8. Droop AP. fqtools: an efficient software suite for modern FASTQ file manipulation. *Bioinformatics* 2016; 32(12): 1883–1884. [doi:10.1093/bioinformatics/btw088](https://doi.org/10.1093/bioinformatics/btw088)
9. Li Z, Liu M, Li A, He K, Wang Y, Peng X, Zheng Z. A preliminary study on the robustness of code generation by large language models. [arXiv:2503.20197](https://arxiv.org/abs/2503.20197), 2025.
10. Bruni M, Gabrielli F, Ghafari M, Kropp M. Benchmarking prompt engineering techniques for secure code generation with GPT models. [arXiv:2502.06039](https://arxiv.org/abs/2502.06039), 2025.
11. Blain D, Noiseux M. Broken by default: a formal verification study of security vulnerabilities in AI-generated code. [arXiv:2604.05292](https://arxiv.org/abs/2604.05292), 2026.
12. Gao Z, Bird C, Barr ET. To type or not to type: quantifying detectable bugs in JavaScript. *ICSE* 2017: 758–769. [doi:10.1109/ICSE.2017.75](https://doi.org/10.1109/ICSE.2017.75)
13. Ray B, Posnett D, Filkov V, Devanbu P. A large scale study of programming languages and code quality in GitHub. *FSE* 2014: 155–165. [doi:10.1145/2635868.2635922](https://doi.org/10.1145/2635868.2635922)
14. Berger ED, Hollenbeck C, Maj P, Vitek O, Vitek J. On the impact of programming languages on code quality: a reproduction study. *ACM Transactions on Programming Languages and Systems* 2019; 41(4): 1–24. [doi:10.1145/3340571](https://doi.org/10.1145/3340571). The original authors' reply is [arXiv:1911.07393](https://arxiv.org/abs/1911.07393).
15. Claessen K, Hughes J. QuickCheck: a lightweight tool for random testing of Haskell programs. *ACM SIGPLAN Notices* 2000; 35(9): 268–279. [doi:10.1145/357766.351266](https://doi.org/10.1145/357766.351266)
16. MacIver DR, Hatfield-Dodds Z, et al. Hypothesis: a new approach to property-based testing. *Journal of Open Source Software* 2019; 4(43): 1891. [doi:10.21105/joss.01891](https://doi.org/10.21105/joss.01891)
17. Vikram V, Lemieux C, Sunshine J, Padhye R. Can large language models write good property-based tests? [arXiv:2307.04346](https://arxiv.org/abs/2307.04346), 2023.
18. Jing L, Wang X, Zhang L, Du SS. PBT-Bench: benchmarking AI agents on property-based testing. [arXiv:2605.15229](https://arxiv.org/abs/2605.15229), 2026.
19. Knight JC, Leveson NG. An experimental evaluation of the assumption of independence in multiversion programming. *IEEE Transactions on Software Engineering* 1986; SE-12(1): 96–109. [doi:10.1109/TSE.1986.6312924](https://doi.org/10.1109/TSE.1986.6312924)
20. Ron J, Baudry B, Monperrus M. N-version programming with coding agents. [arXiv:2606.20158](https://arxiv.org/abs/2606.20158), 2026.
21. Cock PJA, Antao T, Chang JT, et al. Biopython: freely available Python tools for computational molecular biology and bioinformatics. *Bioinformatics* 2009; 25(11): 1422–1423. [doi:10.1093/bioinformatics/btp163](https://doi.org/10.1093/bioinformatics/btp163)
22. Anomaly. The Blood programming language, version 0.0.25. 2026. <https://github.com/anomalyco/blood>
23. National Center for Biotechnology Information. BLAST topics: accepted input formats. <https://blast.ncbi.nlm.nih.gov/doc/blast-topics/> (read 29 December 2026).
24. Daily J. Parasail: SIMD C library for global, semi-global, and local pairwise sequence alignments. *BMC Bioinformatics* 2016; 17: 81. [doi:10.1186/s12859-016-0930-z](https://doi.org/10.1186/s12859-016-0930-z)
25. Jia Y, Harman M. An analysis and survey of the development of mutation testing. *IEEE Transactions on Software Engineering* 2011; 37(5): 649–678. [doi:10.1109/TSE.2010.62](https://doi.org/10.1109/TSE.2010.62)
26. Just R, Jalali D, Inozemtseva L, Ernst MD, Holmes R, Fraser G. Are mutants a valid substitute for real faults in software testing? *FSE* 2014: 654–665. [doi:10.1145/2635868.2635929](https://doi.org/10.1145/2635868.2635929)
