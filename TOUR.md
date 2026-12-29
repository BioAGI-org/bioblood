# A tour of Blood

This page shows features of the language, using code from this project. The quoted compiler errors
are from Blood 0.0.25.

## Failures are part of the signature

```blood
pub fn score(target: str, query: str, options: Options) -> f64 fails { Error }
```

You can see that it can fail, and [`Error`](pairwise.blood) lists how. Call it as if it could not
and the program does not compile:

> `bio.pairwise.score` raises `bio.pairwise.Error`, which is not handled here

Adding `?` passes the failure on, and `?? 0.0` gives a value to use instead.

## Access to the computer is declared too

[`bio.search`](search.blood) uses many processor cores, so it must declare that:

```blood
pub fn scores(query: str, targets: [str], options: Options) -> Vec<i64>
    needs { std.tasks.Tasks } fails { Error }
```

Nothing else in the library `needs` anything, so nothing else can read a file, open a connection
or look at the clock. The compiler refuses a function that
tries without declaring it. Only a program's `main`, or a test, can grant access.

Tests can grant access to a substitute. [biosearch](programs/biosearch/biosearch.blood) reads files, but
[its test](programs/biosearch/biosearch_tests.blood) provides a file system that exists only in
memory. The search tests run once on all the cores and once on a single one, and check that the
answers are the same.

## Rules that numbers must keep

```blood
pub type Penalty = u16 where self <= 1000
```

`open: 11` is fine. Pass a number that might be too big and the compiler says:

> the checker cannot prove this value is in 0..=1000 on this path: guard it first

## Every case is covered

An alignment column is one of three things:

```blood
pub enum Move { Align, Delete, Insert }
```

If a `match` leaves one out, the program does not compile: "no arm matches `Insert`".

## One loop, two programs

Scoring needs only the last row of the table. Aligning must also remember how it got to each cell.
In C these are separate copies of the same loop, written as macros. Here there is one loop, and
what to remember is a parameter:

```blood
priv fn Scorer.fill<K: Keeper>(scorer: Scorer, mut keeper: K) -> Best
```

The compiler builds a version for each `Keeper`. The one for `score` stores nothing.

## Alignments when you ask for them

Two short sequences can have more best alignments than a 64-bit number can count.
[`Alignments`](pairwise.blood) works each one out when a `for` loop asks for it:

```blood
for found in bio.pairwise.align(target, query, .{})? { ... }
```

`count` adds up how many there are without making them. Blood stops on arithmetic overflow rather
than giving a wrong number, and `count` turns that into a failure that you can handle.

## Sixteen at a time, on every core

[`score_batch`](search.blood) is the same method, but each number becomes 16 numbers, one for
each of 16 targets. Then one call shares the batches among the cores:

```blood
let batch_scores = std.tasks.par_map_dynamic(batches, 1) { first => ... }
```

The compiler refuses to let two tasks change the same data.

## Tests that make up their own input

```blood
verify.property(seed: 495, trials: 300) { mut t =>
    let a = sequence(mut t)
    let b = sequence(mut t)
    ...
}
```

[pairwise_tests.blood](pairwise_tests.blood) checks things that must be true of any alignment: the
columns add up to the score, and swapping the sequences changes nothing. When one fails, Blood
looks for a smaller example that still fails.

## One library for Blood, Python and web pages

[cabi.blood](cabi/cabi.blood) is about 100 lines. `blood build` turns it into:

- a library that Python calls through [bioblood.py](cabi/bioblood.py);
- a WebAssembly file of about 400 KB for a [web page](cabi/page.html). The file imports
  nothing from the browser, so it cannot send your sequences anywhere.

## What was awkward

- **Blood is new.** Few people have used it, and it changes often. We are pinned to one version.
- **Closures are limited.** One that uses a variable from outside cannot be kept in a variable.
- **Contracts must be simple.** A `requires` rule may only call code that the compiler can prove
  will finish, and several standard functions do not qualify.
- **Fast text needs care.** Going through a sequence letter by letter as Unicode made us 11 times
  slower than Python at reverse complement. Working on bytes fixed it.
- **You need Clang**, and `wasm-ld` for the web page.
