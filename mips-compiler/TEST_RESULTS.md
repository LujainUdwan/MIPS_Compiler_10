# Baseline test results

Compiler without optimizations (`--opt none`), December 26, 2026.
Python 3.14.3, MARS 4.5, Java 25.

## Samples in MARS

Every program printed the values we expect. The instruction count is the
number of instructions MARS executed, to compare with in Part 2.

| Sample | Covers | Printed | Instructions |
|---|---|---|---|
| sample1 | arithmetic, precedence, negative results | 14 20 5 -50 9 | 83 |
| sample2 | all six comparisons, if/else, equal values | 1 0 1 0 0 1 30 | 149 |
| sample3 | while, variable reassigned inside a branch and a loop | 11 16 9 | 119 |
| sample4 | ternary (nested, inside an expression), copy of a variable | 8 3 8 0 110 2 | 111 |
| sample5 | early return, code after a return, unused variable | -1 0 1 | 103 |
| sample6 | for and while that run zero times, branch never taken | 7 0 10 3 | 132 |
| sample7 | repeated expression, long expression (12 terms) | 25 26 32 121 78 | 115 |
| sample8 | arrays, index computed from an expression | 25 9 16 8 50 50 142 | 333 |
| sample9 | nested for loops, loop limit that changes | 114 3 1 | 346 |
| sample10 | functions, 4 parameters, calls as arguments | 1234 1439 19 55 0 1 12 | 801 |

The example program in README.md also runs, and prints 15.

## Test suite

105 passed, 0 failed:

| File | Tests |
|---|---|
| test_lexer.py | 9 |
| test_parser.py | 9 |
| test_semantic.py | 8 |
| test_codegen.py | 32 |
| test_compiler.py | 26 |
| test_samples.py | 21 |

`test_compiler.py` has the invalid programs (24 of them). Each one must stop
with `error: ...` and write no output file.

## Known limits

- An expression that needs more than ten `$t` registers at once is rejected.
- An array index that is not a constant is not checked against the size.

## Run it again

From the `mips-compiler` folder:

    python compiler.py samples/sample1.txt -o samples/sample1_output.asm
    python -m pytest

The MARS tests are skipped unless `MARS_JAR` holds the path of the MARS jar
file and `java` is on the PATH.


## Constant folding (`--opt cf`)

| Sample | Operations folded | Baseline instructions | With cf | Reduction |
|---|---|---|---|---|
| sample1 | 12 | 73 | 49 | 32.9% |
| sample5 | 1 | 73 | 71 | 2.7% |
| sample7 | 11 | 93 | 71 | 23.7% |
| sample11 | 16 | 123 | 91 | 26.0% |
| sample12 | 9 | 97 | 79 | 18.6% |

The other samples have no operation on two constants, so nothing changes.