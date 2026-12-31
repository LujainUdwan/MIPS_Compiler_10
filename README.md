# MIPS_Compiler_10

A compiler, written in Python, that translates a small integer language into
MIPS32 assembly for the MARS simulator.

## Requirements

- Python 3.10 or newer. The compiler uses only the standard library.
- To run the generated programs: Java and
  [MARS 4.5](https://dpetersanderson.github.io/).
- To run the tests: `pytest`.

## Install

```bash
git clone https://github.com/LujainUdwan/MIPS_Compiler_10.git
cd MIPS_Compiler_10/mips-compiler
pip install pytest
```

Download the MARS `.jar` file and rename it `Mars.jar`. In the commands below,
replace `path/to/Mars.jar` with its location on your machine.

## Compile and run a program

Run these from the `mips-compiler` folder.

```bash
python compiler.py samples/sample1.txt -o sample1.asm
java -jar path/to/Mars.jar nc sm sample1.asm
```

The first command writes the assembly file. The second runs it in MARS and
prints:

```
14
20
5
-50
9
```

If the source program has an error, the compiler prints a message starting with
`error:` and writes no output file.

## Command-line options

| Option | Meaning |
|---|---|
| `source` | The program to compile (required) |
| `-o FILE` | The assembly file to write (required) |
| `--opt FLAG` | The optimization to apply. Default: `none` |

### Optimization flags

| Flag | Optimization |
|---|---|
| `none` | No optimization (the baseline) |
| `cf` | Constant folding |
## Run the tests

```bash
python -m pytest
```

The tests that run the samples in MARS are skipped unless the `MARS_JAR`
environment variable holds the path of the MARS jar file.

Windows PowerShell:

```powershell
$env:MARS_JAR="path/to/Mars.jar"
python -m pytest
```

Mac or Linux:

```bash
MARS_JAR=path/to/Mars.jar python -m pytest
```

## Reproduce the baseline results

Compile a sample, then run it with `ic`, which also prints the number of
instructions MARS executed:

```bash
python compiler.py samples/sample1.txt -o samples/sample1_output.asm --opt none
java -jar path/to/Mars.jar nc sm ic samples/sample1_output.asm
```

The results for all samples, and the known limits of the compiler, are in
[TEST_RESULTS.md](mips-compiler/TEST_RESULTS.md).

## Language Grammar

The compiler supports a small integer programming language that translates into MIPS32 assembly.

The grammar below is written in EBNF notation.

### 1. Notation

- | means OR (alternative).
- { ... } means zero or more repetitions.
- [ ... ] means optional.
- Terminals are written in double quotes.
- ε represents an empty sequence.

### 2. Program Structure

```ebnf
program        = { function_decl } , main_function ;

function_decl  = "int" , identifier , "(" ,
                 [ parameter_list ] , ")" ,
                 block ;

main_function  = "int" , "main" , "(" , ")" ,
                 block ;

parameter_list = parameter , { "," , parameter } ;

parameter      = "int" , identifier ;
```

### 3. Blocks and Statements

```ebnf
block          = "{" , { statement } , "}" ;

statement      = variable_decl
               | array_decl
               | assignment
               | if_statement
               | while_statement
               | for_statement
               | print_statement
               | return_statement
               | block ;

variable_decl  = "int" , identifier ,
                 [ "=" , expression ] , ";" ;

array_decl     = "int" , identifier ,
                 "[" , integer , "]" , ";" ;

assignment     = identifier , "=" , expression , ";"
               | identifier , "[" , expression , "]" ,
                 "=" , expression , ";" ;

print_statement = "print" , "(" , expression , ")" , ";" ;

return_statement = "return" , expression , ";" ;
```

### 4. Conditional Statements and Loops

```ebnf
if_statement   = "if" , "(" , condition , ")" ,
                 block ,
                 [ "else" , block ] ;

while_statement = "while" , "(" , condition , ")" ,
                  block ;

for_statement  = "for" , "(" ,
                 for_init , ";" ,
                 condition , ";" ,
                 for_update ,
                 ")" , block ;

for_init       = identifier , "=" , expression ;

for_update     = identifier , "=" , expression ;
```

### 5. Expressions and Operators

```ebnf
expression     = ternary_expression ;

ternary_expression = comparison ,
                     [ "?" , expression ,
                       ":" , expression ] ;

condition      = comparison ;

comparison     = additive_expression ,
                 [ comparison_operator ,
                   additive_expression ] ;

comparison_operator = "<" | ">" | "<=" | ">="
                    | "==" | "!=" ;

additive_expression = multiplicative_expression ,
                      { ("+" | "-") ,
                        multiplicative_expression } ;

multiplicative_expression = primary ,
                            { "*" , primary } ;

primary        = integer
               | identifier
               | array_access
               | function_call
               | "(" , expression , ")" ;

array_access   = identifier , "[" , expression , "]" ;

function_call  = identifier , "(" ,
                 [ argument_list ] , ")" ;

argument_list  = expression , { "," , expression } ;
```

### 6. Identifiers and Numbers

```ebnf
identifier     = letter , { letter | digit | "_" } ;

integer        = digit , { digit } ;

letter         = "A"…"Z" | "a"…"z" ;

digit          = "0"…"9" ;
```

### 7. Operator Precedence

Operators are evaluated in the following order, from highest to lowest:

1. Parentheses: ( )
2. Multiplication: *
3. Addition and subtraction: +, -
4. Comparisons: <, >, <=, >=, ==, !=
5. Ternary operator: ? :

Operators at the same arithmetic precedence level are evaluated from left to right. Comparison expressions must not be chained unless explicitly supported by the parser.

### 8. Example Program

```c
int multiply(int a, int b) {
    return a * b;
}

int main() {
    int x = 5;
    int y = 3;
    int result;

    result = multiply(x, y);

    if (result > 10) {
        print(result);
    } else {
        print(0);
    }

    return 0;
}
```

The compiler translates valid source programs into MIPS32 assembly that can be executed using the MARS simulator.
