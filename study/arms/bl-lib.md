# Your tools: Blood 0.0.25 and BioBlood

Blood is a new language. Do not guess from other languages: read the guide.

- `./blood guide` and `./blood guide language` explain the language. `./blood guide std` lists the everyday library.
  `./blood guide list` shows the other topics, such as `effects`, `testing` and `traps`.
- `./blood check` checks the code, `./blood lint` looks for poor style, and `./build.sh` builds the program that `./run`
  starts. Look things up with `./blood map --sig 'std.text.*'` and `./blood show NAME`.
- For tests: `./blood test`, with tests in `app_tests.blood`. The package `verify`, which makes up test input, is ready
  to use in tests; see `./blood guide testing`.
- The program may use the standard library and **BioBlood**, a port of parts of Biopython. Use BioBlood wherever it helps.
  It is ready to use as `bio`: sequence files, alignment, translation, melting temperatures and more. List it with
  `./blood map --sig 'bio.*'`. You may read its documentation and source in `{TOOLS}/bioblood`.
