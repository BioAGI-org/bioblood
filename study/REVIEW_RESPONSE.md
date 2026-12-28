# Response to the reviewers

28 December 2026. Three AI agents (Claude Opus 5.6) reviewed draft 1 of the paper, at commit `b07c78a`: one for methods and statistics, one for bioinformatics, one to check facts. They were given the files, and not our opinion of
them. All three asked for a major revision, and they were right. We checked each main point ourselves before acting on it.

All three are the same AI model that wrote the paper, so they may share its blind spots. This does not replace review by people.

## Changed the paper

| Point | What we found | What we did |
|---|---|---|
| The worked example alone was never tested as a baseline (methods) | Confirmed. It catches 76% of the silent mistakes, with no agent | New section 3.3, table row, figure bar, abstract and conclusion |
| "The list did harm" is fragile (methods, facts) | Confirmed. *t* interval −15.3 to 1.5, sign-flip p = 0.12 | We now say there is no evidence that it helped. Both our planned rule and why we do not rely on it are given |
| We doubted a result for Blood but believed a similar one against the list (methods) | Fair. We used two standards | The same stricter tests are now applied to both, and neither holds |
| The title claimed that a second version was the cause (all three) | Not tested. At least 12 of 20 agents with the list also wrote one: P01 Python, P02 both, P04 both, P05 Python, P06 both, P07 both, P08 Python and P09 Python | New title. We say it does not explain the difference |
| "Independent" checks (methods) | Agents were told that the program was correct | Word removed. It is now the first limitation |
| The restriction enzyme task is wrong (bioinformatics) | Confirmed with Biopython for BsaI, BbvCI and AciI | New section 3.5, `ERRATA.md`, and a main conclusion |
| `ß` affects the shared reader and the reference, not one program (facts, bioinformatics) | Confirmed | Corrected |
| "99% of silent errors" hides a selected denominator (all three) | Correct | Stated in the abstract, methods and limitations |
| "Performed alike" is not what the data show (methods) | Correct | "No clear difference", with the range that remains possible |
| "Bioinformatics code" is too broad (bioinformatics) | Agreed | "Small sequence utilities", with a list of what is missing |
| Commit dates are only our own word (facts) | Correct | Stated in section 2.5, with the restart of experiment A |
| Claims about CrossHair and loops (facts) | One bounded proof had been missed | Corrected |
| BioBlood numbers had no log (facts) | Correct | Rerun and logged in `bench/check_alignments.txt`. Unlogged numbers removed |
| Thin related work (bioinformatics) | Agreed | Added Giannoulatou 2014, Knight and Leveson 1986, and Ron 2026, which found the same failure that our enzyme task shows |
| Wrong `git log` range in the README (facts) | Correct | Fixed |

## Changed the plan for experiment D

The list arm is gone. The "wanted" answers are no longer shown to raters. An expert sheet comes first. Second agents are told that the program may be wrong. Good and bad input are measured apart. There is a pilot with a rule
for stopping, then three runs for each cell, with sign-flip tests. The false statement about BLAST's gap costs is gone, and the choices that nobody could guess are now in the requests.

## Not done, and why

- **Rerunning experiments B and B2 with agents who are not told that the program is correct.** This is the right thing to do. Experiment D does it.
- **Coding what all 40 agents did, to separate a second version from the list.** The two are mixed up with which program each agent had. We think a planned test (experiment D) is better than more analysis of these runs.
- **Repairing the ten tasks in place.** The results belong to the tasks as they were. The faults are listed in `ERRATA.md`, and new experiments will use corrected copies.
- **Tasks with genome coordinates, variants or table joins.** Agreed that this is where many real silent errors arise. It needs new tasks and new reference answers, and is the best next step after D.
- **Review by a human expert.** Still needed. `vague/EXPERT_SHEET.md` is a first step.

## Second round

A fourth agent, who had not seen the first round, reviewed the revision at commit `20ed986`. It asked for a minor revision of the paper and a larger one of the plan. We confirmed its main points.

| Point | What we did |
|---|---|
| The example catches obvious mistakes, not subtle ones | Confirmed: 292 of 313 against 6 of 53. New Table 3, and changes to the abstract, advice and conclusion. This is the most useful point anyone made |
| The bad-input count was mislabelled: 47 should be 28 | Corrected. The 47 also affected good input in ways that were not silent |
| The examples' answers come from the same reference as the tests | Stated in methods and limitations. "Someone had established" is deleted |
| Leave-one-out was reported selectively | Both methods are now given and logged, with the result that goes the other way |
| ERRATA said that no test covers the faults. Two are built in | Corrected |
| BsaI cuts outside its site, which our task cannot describe | BbvCI is now the example, and the check is logged in `results/followup/enzyme_strands.md` |
| "Plus" in Figure 1 suggested steps | Relabelled |
| The pilot rule could approve a test that cannot succeed | New rule in the plan |
| The plan treated an unclear result as no effect | Reworded |
| The expert sheet led the reader | Rewritten, with free answers |
