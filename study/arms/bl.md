# Your tools: Blood 0.0.25, standard library only

Blood is a new language. Do not guess from other languages: read the guide.

- `./blood guide` and `./blood guide language` explain the language. `./blood guide std` lists the everyday library.
  `./blood guide list` shows the other topics, such as `effects`, `testing` and `traps`.
- `./blood check` checks the code, `./blood lint` looks for poor style, and `./build.sh` builds the program that `./run`
  starts. Look things up with `./blood map --sig 'std.text.*'` and `./blood show NAME`.
- For tests: `./blood test`, with tests in `app_tests.blood`. The package `verify`, which makes up test input, is ready
  to use in tests; see `./blood guide testing`.
- The program itself may use only the standard library.
