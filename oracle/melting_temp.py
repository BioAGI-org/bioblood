"""Write melting_temp_golden_tests.blood: what biop-ai's MeltingTemp answers, for Blood to match."""

import random
import re
import warnings

from Bio import BiopythonWarning
from Bio.Seq import Seq
from Bio.SeqUtils import MeltingTemp as mt

warnings.simplefilter("ignore", BiopythonWarning)
random.seed(277)
NN_NAMES = "DNA_NN1 DNA_NN2 DNA_NN3 DNA_NN4 RNA_NN1 RNA_NN2 RNA_NN3 R_DNA_NN1".split()
NN_TABLES = {name: getattr(mt, name) for name in NN_NAMES}
# No built-in table charges for a T at the 5' end, so make one that does.
NN_TABLES["T_PENALTY"] = mt.make_table(mt.DNA_NN4, {"init_5T/A": (0.4, 0.1)})
PAIR = str.maketrans("ACGT", "TGCA")
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# Python has one error type, so its message tells us which Blood error to expect.
ERRORS = {
    r"characters (.*) in the sequence are not valid": "InvalidLetters",
    r"ambiguous bases": "AmbiguousLetters",
    r"sequence is missing|division by zero|index out of range": "SequenceTooShort",
    r"do not overlap at shift=(\S+),": "NoOverlap",
    r"no thermodynamic data for neighbors '(.*)' available": "NoThermodynamicData",
    # Method 7 stops at math.log(0) instead, whose message depends on the Python version.
    r"ion concentration of zero|math domain error|expected a positive input": "NoSalt",
    r"'method' are 1-7": "UnknownSaltCorrection",
    r"method 5 not applicable": "SaltCorrectionNeedsEntropy",
    r"'valueset' are 1-8": "UnknownValueSet",
    r"'GC' is missing or negative": "MissingGc",
    r"'fmdmethod' must be": "UnknownFormamideMethod",
}


def blood(value):
    """Write a Python value as Blood."""
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, tuple):
        return ".Some(.{ " + ", ".join(f"{k}: {v!r}" for k, v in zip("abcd", value)) + " })"
    return f'"{value}"' if isinstance(value, str) else repr(value)


def options(**values):
    """Write keyword arguments as a Blood options struct."""
    return ".{ " + ", ".join(f"{k}: {blood(v)}" for k, v in values.items()) + " }"


def error(message, number):
    """Write a Python error message as a Blood error. A bad option is reported with its number."""
    for pattern, name in ERRORS.items():
        if found := re.search(pattern, message):
            break
    else:
        raise ValueError(f"no Blood error for {message!r}")
    field = {
        "InvalidLetters": lambda: f'letters: "{found[1].replace(", ", "")}"',
        "NoOverlap": lambda: f"shift: {found[1]}",
        "NoThermodynamicData": lambda: f'neighbors: "{found[1]}"',
        "UnknownSaltCorrection": lambda: f"method: {number}",
        "UnknownValueSet": lambda: f"valueset: {number}",
        "UnknownFormamideMethod": lambda: f"method: {number}",
    }.get(name)
    return f".Err(.{name} {{ {field()} }})" if field else f".Err(.{name})"


def answer(function, *args, number=None, **kwargs):
    """Write what the Python answers as a Blood Result."""
    try:
        return f".Ok({float(function(*args, **kwargs))!r})"
    except (ValueError, ZeroDivisionError, IndexError) as problem:
        return error(str(problem), number)


def table(name, kind, rows):
    """Write one list of cases."""
    print(f"const {name}: [{kind}; {len(rows)}] = [")
    for row in rows:
        print(f"    ({row}),")
    print("]\n")


def sequence(letters, low=1, high=40):
    """Make up a sequence."""
    return "".join(random.choices(letters, k=random.randint(low, high)))


def salts():
    """Make up some salts, often without magnesium."""
    return {
        "Na": random.choice([0.0, 1.0, 7.0, 50.0, 100.0, 1000.0]),
        "K": random.choice([0.0, 0.0, 20.0]),
        "Tris": random.choice([0.0, 0.0, 10.0]),
        "Mg": random.choice([0.0, 0.0, 0.5, 1.5, 10.0]),
        "dNTPs": random.choice([0.0, 0.0, 0.6, 2.0]),
    }


def lower(values):
    """Spell the salts as Blood does."""
    return {k.lower(): v for k, v in values.items()}


def letter_cases(function):
    """Try every letter in front of an A, in both cases, with and without the checks."""
    for letter in LETTERS + LETTERS.lower():
        for check, strict in [(True, True), (False, True), (False, False)]:
            wanted = answer(function, letter + "A", check=check, strict=strict)
            yield f'"{letter}A", {options(check=check, strict=strict)}, {wanted}'


def wallace_cases():
    yield from letter_cases(mt.Tm_Wallace)
    sequences = ["", "WSWS", "JACFFE", "acg uuu 12-3 N", "MKWVTFISLLFLFSSAYS"]
    sequences += [sequence("ACGT") for _ in range(10)]
    sequences += [sequence("ACGTUacgtnBDHIKMNRSVWXY -5") for _ in range(20)]
    for seq in sequences:
        for check, strict in [(True, True), (True, False), (False, False)]:
            wanted = answer(mt.Tm_Wallace, seq, check=check, strict=strict)
            yield f'"{seq}", {options(check=check, strict=strict)}, {wanted}'


def gc_cases():
    yield from letter_cases(mt.Tm_GC)
    for n in range(300):
        letters = random.choice(["ACGT", "ACGTX", "ACGTUacgtnxBDHKMNRSVWXY ", "ACGTACGTACGTE"])
        chosen = {
            "check": random.random() < 0.8,
            "strict": random.random() < 0.4,
            "valueset": n % 10,
            "mismatch": random.random() < 0.8,
        }
        if n % 3 == 0:
            chosen["userset"] = (70.0, 0.5, 600.0, 1.5)
            chosen["saltcorr"] = random.randint(0, 8)
        seq, ions = sequence(letters), salts()
        number = chosen["valueset"] if chosen["valueset"] in (0, 9) else chosen.get("saltcorr")
        wanted = answer(mt.Tm_GC, seq, **chosen, **ions, number=number)
        yield f'"{seq}", {options(**chosen, **lower(ions))}, {wanted}'


def salt_cases():
    for n in range(300):
        method, ions = n % 9, salts()
        seq = "" if n % 10 == 0 else sequence("ACGTNSacg")
        wanted = answer(mt.salt_correction, seq=seq, method=method, **ions, number=method)
        yield f"{options(method=method, seq=seq, **lower(ions))}, {wanted}"
    # Method 7 changes its formula near 101.6 mM sodium and near 6.45 mM with these amounts.
    for sodium, magnesium in [(101.0, 0.5), (102.0, 0.5), (6.4, 1.5), (6.5, 1.5)]:
        chosen = {"method": 7, "seq": "ACGTTGCAAT"}
        wanted = answer(mt.salt_correction, Na=sodium, Mg=magnesium, **chosen)
        yield f"{options(na=sodium, mg=magnesium, **chosen)}, {wanted}"


def chem_cases():
    for n in range(60):
        percent_gc = random.choice([None, -1.0, 0.0, 41.5, 100.0])
        chosen = {
            "DMSO": random.choice([0.0, 3.0, 10.0]),
            "fmd": random.choice([0.0, 1.25, 5.0]),
            "DMSOfactor": random.choice([0.75, 0.6]),
            "fmdfactor": random.choice([0.65, 0.72]),
            "fmdmethod": n % 4,
        }
        wanted = answer(mt.chem_correction, 70, GC=percent_gc, **chosen, number=n % 4)
        names = ["dmso", "fmd", "dmso_factor", "fmd_factor", "fmd_method"]
        text = options(**dict(zip(names, chosen.values()))).removesuffix(" }")
        gc = ".None" if percent_gc is None else f".Some({percent_gc})"
        yield f"{text}, gc: {gc} }}, {wanted}"


def nn_case(seq, c_seq="", shift=0, nn="DNA_NN3", rna_ends=False, dnac=(25.0, 25.0), **more):
    """Write one Tm_NN case. The Blood fields are those of the Case struct below."""
    chosen = {"check": True, "strict": True, "selfcomp": False, "saltcorr": 5} | more
    ions = {k: chosen.pop(k) for k in ("Na", "K", "Tris", "Mg", "dNTPs") if k in chosen}
    wanted = answer(
        mt.Tm_NN, seq, c_seq=c_seq, shift=shift, nn_table=NN_TABLES[nn],
        de_table=mt.RNA_DE1 if rna_ends else mt.DNA_DE1, dnac1=dnac[0], dnac2=dnac[1],
        **chosen, **ions, number=chosen["saltcorr"],
    )
    fields = {"seq": seq, "c_seq": c_seq, "shift": shift, "nn": nn.lower(), "rna_ends": rna_ends}
    fields |= {"dnac1": dnac[0], "dnac2": dnac[1]} | chosen | lower(ions)
    return f"{options(**fields)}, {wanted}"


def table_entry_cases():
    """Use every entry of every table at least once."""
    for name in NN_NAMES + ["DNA_IMM1"]:
        nn = name if name in NN_NAMES else "DNA_NN3"
        for top, bottom in (key.split("/") for key in getattr(mt, name) if key[2] == "/"):
            yield nn_case(f"GG{top}GG", f"CC{bottom}CC", nn=nn, strict=False)
    for top, bottom in (key.split("/") for key in mt.DNA_TMM1):
        yield nn_case("GACG" + top, "CTGC" + bottom, strict=False)
    for rna_ends, table in [(False, mt.DNA_DE1), (True, mt.RNA_DE1)]:
        for top, bottom in (key.split("/") for key in table):
            shift = top.startswith(".") - bottom.startswith(".")
            top, bottom = top.strip("."), bottom.strip(".")
            yield nn_case(top + "GACG", bottom + "CTGC", shift, rna_ends=rna_ends, strict=False)


def random_duplex():
    """Make a duplex with up to two mismatches and with ragged ends. Returns seq, c_seq, shift."""
    seq = sequence("ACGT", 2, 30)
    c_seq = list(seq.translate(PAIR))
    for _ in range(random.choice([0, 0, 1, 1, 2])):
        c_seq[random.choice([0, -1, random.randrange(len(seq))])] = random.choice("ACGTI")
    shift = random.choice([0, 0, 0, 1, 1, 2, 3, -1, -1, -2, -3])
    c_seq = "".join(c_seq[max(-shift, 0) :])
    if shift > 0:
        c_seq = sequence("ACGT", shift, shift) + c_seq
    if random.random() < 0.3:
        c_seq = c_seq[: -random.randint(1, 3)]
    elif random.random() < 0.3:
        c_seq += sequence("ACGT", 1, 3)
    return seq, c_seq, shift


def random_nn_cases():
    for n in range(400):
        seq, c_seq, shift = random_duplex() if n % 4 else (sequence("ACGT", 2, 30), "", 0)
        yield nn_case(
            seq, c_seq, shift, nn=list(NN_TABLES)[n % 9], rna_ends=n % 3 == 0,
            dnac=random.choice([(25.0, 25.0), (250.0, 0.0), (500.0, 100.0)]),
            strict=random.random() < 0.5, selfcomp=n % 5 == 0, saltcorr=random.randint(0, 8),
            **salts(),
        )


def awkward_nn_cases():
    yield nn_case("")
    yield nn_case("A")
    yield nn_case("A", saltcorr=7, Mg=1.5, Na=0.0)
    yield nn_case("ACGT", " ")
    yield nn_case("ACGIACGT")
    yield nn_case("acgu ugca 12")
    yield nn_case("ACGTN")
    yield nn_case("ACGTACGT", "TGCANGCAE")
    yield nn_case("ACGTACGT", "TGCANGCA", check=False)
    yield nn_case("ACGTACGT", "TGCANGCA", check=False, strict=False)
    yield nn_case("ACGSNacgu", check=False, strict=False)
    yield nn_case("ATTAs", nn="DNA_NN1", check=False, strict=False)
    yield nn_case("ATTASATTA", nn="DNA_NN1", check=False, strict=False)
    for shift in (7, 8, 12, -7, -8, -9):
        yield nn_case("ACGTACGT", "TGCATGCA", shift, strict=False)


print("""\
// Generated by oracle/melting_temp.py from biop-ai. Do not edit.
namespace bio.melting_temp.golden

/// One `tm_nn` call. The tables are given by name.
struct Case {
    seq: str, c_seq: str, shift: i64, nn: str, rna_ends: bool, dnac1: f64, dnac2: f64
    check: bool, strict: bool, selfcomp: bool, saltcorr: u64
    na: f64 = 50.0, k: f64 = 0.0, tris: f64 = 0.0, mg: f64 = 0.0, dntps: f64 = 0.0
}
""")
RESULT = "Result<f64, bio.melting_temp.Error>"
table("WALLACE", f"(str, bio.melting_temp.WallaceOptions, {RESULT})", list(wallace_cases()))
table("GC", f"(str, bio.melting_temp.GcOptions, {RESULT})", list(gc_cases()))
table("SALT", f"(bio.melting_temp.SaltOptions, {RESULT})", list(salt_cases()))
table("CHEM", f"(bio.melting_temp.ChemOptions, {RESULT})", list(chem_cases()))
table("NN_ENTRIES", f"(Case, {RESULT})", list(table_entry_cases()))
table("NN_RANDOM", f"(Case, {RESULT})", list(random_nn_cases()))
table("NN_AWKWARD", f"(Case, {RESULT})", list(awkward_nn_cases()))
print('''\
test "tm_wallace matches biop-ai" {
    for i in 0..WALLACE.len() {
        assert agrees(try bio.melting_temp.tm_wallace(WALLACE[i].0, WALLACE[i].1), WALLACE[i].2)
    }
}

test "tm_gc matches biop-ai" {
    for i in 0..GC.len() {
        assert agrees(try bio.melting_temp.tm_gc(GC[i].0, GC[i].1), GC[i].2)
    }
}

test "salt_correction matches biop-ai" {
    for i in 0..SALT.len() {
        assert agrees(try bio.melting_temp.salt_correction(SALT[i].0), SALT[i].1)
    }
}

test "chem_correction matches biop-ai" {
    for i in 0..CHEM.len() {
        assert agrees(try bio.melting_temp.chem_correction(70.0, CHEM[i].0), CHEM[i].1)
    }
}

test "tm_nn matches biop-ai for every table entry" {
    for i in 0..NN_ENTRIES.len() { assert agrees(melt(NN_ENTRIES[i].0), NN_ENTRIES[i].1) }
}

test "tm_nn matches biop-ai on random duplexes" {
    for i in 0..NN_RANDOM.len() { assert agrees(melt(NN_RANDOM[i].0), NN_RANDOM[i].1) }
}

test "tm_nn matches biop-ai on awkward input" {
    for i in 0..NN_AWKWARD.len() { assert agrees(melt(NN_AWKWARD[i].0), NN_AWKWARD[i].1) }
}

/// The same error, or the same number to within one part in 10^11.
fn agrees(
    ours: Result<f64, bio.melting_temp.Error>,
    python: Result<f64, bio.melting_temp.Error>,
) -> bool {
    match (ours, python) {
        (.Ok(a), .Ok(b)) => (a - b).abs() <= 1e-11 * b.abs()
        _ => ours == python
    }
}

fn melt(case: Case) -> Result<f64, bio.melting_temp.Error> {
    try bio.melting_temp.tm_nn(case.seq, .{
        c_seq: case.c_seq.clone()
        shift: case.shift
        nn_table: nn_table(case.nn)
        de_table: dangling_ends(case.rna_ends)
        dnac1: case.dnac1
        dnac2: case.dnac2
        check: case.check
        strict: case.strict
        selfcomp: case.selfcomp
        saltcorr: case.saltcorr
        na: case.na
        k: case.k
        tris: case.tris
        mg: case.mg
        dntps: case.dntps
    })
}

fn dangling_ends(rna: bool) -> Map<str, bio.melting_temp.Energy> {
    if rna { bio.melting_temp.rna_de1() } else { bio.melting_temp.dna_de1() }
}

fn nn_table(name: str) -> Map<str, bio.melting_temp.Energy> {
    match name {''')
for name in NN_NAMES:
    print(f'        "{name.lower()}" => bio.melting_temp.{name.lower()}()')
print("""\
        _ => {
            let table = bio.melting_temp.dna_nn4()
            table.insert("init_5T/A", .{ enthalpy: 0.4, entropy: 0.1 })
            table
        }
    }
}""")
