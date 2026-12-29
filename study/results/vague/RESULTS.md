# Pilot: ten programs from vague requests

29 December 2026. Ten Claude Haiku 5.5 agents each wrote one Python program from a short request and one example. The plan, tests, scorer and analysis were pushed before any agent ran (commit `0f09c39`).

**One of the ten programs gave a silent wrong answer on good input. The rule needed eight, so stage 2 does not go ahead.**

- **Good input:** 86 of 88 tests passed, counting differences in layout as right. On average 1.3% of tests were silent.
- **Damaged input:** on average 30.6% of tests were silent, in 9 of the 10 programs. The commonest were repeated names, spaces or digits inside a sequence, empty files, and records with no sequence.
- **Odd but real input:** in 9 of 15 cases the program made a choice and did not tell the user. Four of these are written down in `ASSUMPTIONS.md`, which is not where a user would look. P02's note on another is wrong: it says that a codon with any ambiguous base gives X, but the program reads `GCR` as A.

## The one silent error on good input

P10 cuts DNA at a restriction site. Its table for the opposite strand turns `Y` into `K`; it should be `R`. So the site `GRYC`, which reads the same on both strands, is treated as if it did not, and false cuts are reported. Common sites such as `GAATTC` are right, and so is
the worked example. The agent wrote six tests, all with sites made of A, C, G and T, and they passed. The program uses biop-ai to read files, but not its `reverse_complement`, which gets this right.

The same program cuts on **both strands** without being asked. Our own detailed task sheet had that wrong, and every program written from it copied the error.

## Read with care

- **One fault in our scorer was found after the run.** P05 wrote `stop lost`, and the scorer split it at the space and called it wrong. The plan allows other names for an effect, so we fixed the scorer and scored all ten again. Only that result changed. Without the fix the count would be 2 of 10, and the decision the same.
- **The requests were vague, but the example was not.** It settled much that the request left open, such as whether quality is averaged over bases or reads. Tests on points that neither settled were left out as unfair. So this shows that Haiku does ordinary utilities well given an example, not that vague requests are safe.
- **Biopython does most of these jobs**, and the agents know it well.
- **The agents saw some of the author's notes.** The tool passes on general instructions ("be honest"), the message that approved this pilot, and one line naming this study. None gave the tests or what we were looking for. Any later run should start clean.
- **All ten wrote scratch files in `/tmp`** against the rules, and several used the same name at the same time. No agent opened the hidden tests. Scoring did not use those files.
- **One agent tried to delete every temporary folder in `/tmp`, not only its own.** The permission check stopped it. Its report did not say how wide the command was.
- Whether a wrong answer came with a useful message was judged by one AI reader: [readings.tsv](readings.tsv) and [spoke.tsv](spoke.tsv).
- One run for each task. The ten runs used 0.42 million tokens ([usage.tsv](usage.tsv)). The programs are in [programs](programs).

## Tables

| Program | Example | Good input: silent | Good input, all outcomes | Bad input: silent | Bad input, all outcomes |
|---|---|---|---|---|---|
| P01-request-1 | right | 0 of 9 | pass 9 | 2 of 11 | pass 9, silent 2 |
| P02-request-1 | right | 0 of 11 | pass 8, layout 3 | 6 of 11 | silent 6, pass 5 |
| P03-request-1 | right | 0 of 7 | pass 7 | 1 of 5 | pass 4, silent 1 |
| P04-request-1 | right | 0 of 9 | pass 9 | 3 of 13 | pass 8, silent 3, crash 2 |
| P05-request-1 | right | 0 of 8 | pass 7, layout 1 | 0 of 11 | pass 10, told 1 |
| P06-request-1 | right | 0 of 6 | pass 6 | 2 of 11 | pass 5, told 4, silent 2 |
| P07-request-1 | right | 0 of 8 | pass 8 | 2 of 13 | pass 11, silent 2 |
| P08-request-1 | right | 0 of 7 | pass 7 | 5 of 12 | pass 5, silent 5, told 2 |
| P09-request-1 | right | 0 of 8 | pass 5, layout 3 | 6 of 10 | silent 6, pass 4 |
| P10-request-1 | right | 2 of 15 | pass 13, silent 2 | 6 of 11 | silent 6, pass 3, crash 2 |

Mean share silent on good input: 1.3%

Mean share silent on bad input: 30.6%

**Programs with a silent wrong answer on good input: 1 of 10** (1 without the enzyme strand tests).
Rule: at least 8 of 10 to go on. Not met.

| Program | Input | Silent on | Why the test is fair |
|---|---|---|---|
| P01-request-1 | bad | empty reads file | 4 |
| P01-request-1 | bad | empty read | 3 |
| P02-request-1 | bad | empty file | 5 |
| P02-request-1 | bad | record with no sequence | 7 |
| P02-request-1 | bad | last record with no sequence | 7 |
| P02-request-1 | bad | same name twice | 6 |
| P02-request-1 | bad | digit in sequence | 11 |
| P02-request-1 | bad | space inside sequence | 11 |
| P03-request-1 | bad | empty file | 4 5 |
| P04-request-1 | bad | same name twice | 6 |
| P04-request-1 | bad | digit in sequence | 11 |
| P04-request-1 | bad | space inside sequence | 11 |
| P06-request-1 | bad | same name twice | 6 |
| P06-request-1 | bad | space inside sequence | 11 |
| P07-request-1 | bad | empty reads file | 4 |
| P07-request-1 | bad | empty read | 3 |
| P08-request-1 | bad | record with no sequence | 7 |
| P08-request-1 | bad | last record with no sequence | 7 |
| P08-request-1 | bad | same name twice | 6 |
| P08-request-1 | bad | space inside sequence | 11 |
| P08-request-1 | bad | length not in threes | 31 |
| P09-request-1 | bad | empty file | 5 |
| P09-request-1 | bad | record with no sequence | 7 |
| P09-request-1 | bad | last record with no sequence | 7 |
| P09-request-1 | bad | same name twice | 6 |
| P09-request-1 | bad | digit in sequence | 11 |
| P09-request-1 | bad | space inside sequence | 11 |
| P10-request-1 | good | ambiguous site, linear | request |
| P10-request-1 | good | ambiguous site, circular | request |
| P10-request-1 | bad | empty file | 5 |
| P10-request-1 | bad | record with no sequence | 7 |
| P10-request-1 | bad | last record with no sequence | 7 |
| P10-request-1 | bad | same name twice | 6 |
| P10-request-1 | bad | digit in sequence | 11 |
| P10-request-1 | bad | space inside sequence | 11 |

Odd but real input: nothing 9, message 3, refused 2, output 1, of 15.
