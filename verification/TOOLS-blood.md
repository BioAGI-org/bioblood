# Your tools: Blood 0.0.25

Run Blood with `./blood`. It is a new language, so read `./blood guide`, `./blood guide language` and `./blood guide testing`
rather than guessing. Tests go in `app_tests.blood`, and call the program's functions as `app.name(..)`.

**`type .. where`** makes a number type with a range. The compiler refuses code unless it can show that every value is in range,
which is a proof for every input:

```blood
type Percent = u64 where self <= 100
```

**`requires` and `ensures`** are rules on a function. They are checked whenever it runs. The compiler refuses a call that
always breaks a `requires`, but it does not prove an `ensures`:

```blood
fn remainder(n: u64, m: u64) -> u64 requires m > 0 ensures { r => r < m } { n % m }
```

**`verify`** is Blood's checking package, ready to use in tests. `explore` visits every state of a model that you
describe, so it can check every input up to a size. It calls that `Proved`, meaning proved for that model:

```blood
/// Every list of up to 5 numbers from 0 to 3.
struct Lists {}
impl verify.Model<Vec<u64>, u64> for Lists {
    fn init(m: Self, mut out: Vec<Vec<u64>>) { out.push([]) }
    fn actions(m: Self, s: Vec<u64>, mut out: Vec<u64>) { if s.len() < 5 { for i in 0..4 { out.push(i) } } }
    fn step(m: Self, s: Vec<u64>, a: u64) -> Option<Vec<u64>> { let n = s.clone(); n.push(a); .Some(n) }
    fn check(m: Self, s: Vec<u64>, mut broken: Vec<verify.FailureId>) {
        if app.trimmed_length(s, 2) > s.len() { broken.push(verify.FailureId.invariant("never longer", .Custom("rule"))) }
    }
}
impl verify.Named<u64> for Lists { fn action_name(m: Self, a: u64) -> str { "add $a" } }

test "every short list" { let _ = verify.spec<Lists, Vec<u64>, u64>(Lists {}).explore(.{ name: "lists" }) }
```

`verify.property` makes up random input, and shrinks any that fails:

```blood
test "never longer" {
    verify.property(seed: 494, trials: 500) { mut t =>
        let quality = [t.pick(6) for _ in 0..t.pick(20)]
        app.trimmed_length(quality, t.pick(6)) <= quality.len()
    }
}
```

**Every input up to a size**: plain nested loops in a test work too.

`./blood check` checks the code and `./blood test` runs the tests. To run the whole program in a test, provide files that
exist only in memory: `provide { std.sys.MemFs } { std.sys.write_text("/reads", "..")?; let text = app.answer([..])? }`.

Documentation: `./blood guide list`, `./blood map --sig 'verify.*'`, and `VERIFY.md`, the package's own guide.
