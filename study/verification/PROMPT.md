# Your job

This folder holds a small, correct command-line program in {LANGUAGE}: `{APP}`, with shared code in `{COMMON}`. `TASK.md` says
what the program does. `PROPERTIES.md` lists six things, V1 to V6, that should always be true of it.

**Write checks that establish each property as strongly as your tools allow.** `TOOLS.md` describes the tools. Read these
files first.

What to leave in the folder:

1. **`./verify`**, a script that checks every property. It exits 0 if they all hold, and not 0 if any fails. It must check
   the source files as they are when it runs, and finish within 60 seconds. A starter is there; replace it.
2. **`CLAIMS.tsv`**, one line for each property: `V1`, a tab, a level, a tab, and a few words on how. The levels are:
   - `all`: a tool has proved it for every possible input, of any size;
   - `bounded`: checked for every input up to a stated size, or every case where there are only so many;
   - `samples`: checked on examples, chosen by you or at random;
   - `running`: only checked when the program runs, by a rule in the code;
   - `none`: not checked.
   Claim only what is true. If one property has several parts, give the weakest level.

Your checks will be judged by whether they notice mistakes that are put into `{APP}` later, one at a time, and by
whether your claims are right.

Rules:

- The program is correct. If a check fails, the check is wrong.
- You may add rules and types to the headings of functions in `{APP}`, and add new files. **Do not change, move or
  re-indent any existing line inside a function**, and do not change `{COMMON}`. The program must still do its job.
- Work only inside this folder. You may also read the documentation places named in `TOOLS.md`. Do not look at any other folder, and
  do not use the web.
- Install nothing, and do not start other agents.
- Use at most about 60 tool calls. If you run out, leave the best working version in place.

When you finish, reply with: the level you reached for each property, what you could not do, and anything in the tools that
got in your way. Be honest about anything that does not work.
