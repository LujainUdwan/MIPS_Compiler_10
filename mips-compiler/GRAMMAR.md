# Grammar (draft: agree on it as a group)

`*` means repeated, `?` means optional, `|` means "or".

    program   = function* main
    function  = "int" NAME "(" params? ")" block
    main      = "int" "main" "(" ")" block
    params    = "int" NAME ("," "int" NAME)*
    block     = "{" statement* "}"

    statement = "int" NAME ("=" expr)? ";"
              | "int" NAME "[" NUMBER "]" ";"
              | assign ";"
              | NAME "[" expr "]" "=" expr ";"
              | "if" "(" condition ")" block ("else" block)?
              | "while" "(" condition ")" block
              | "for" "(" assign ";" condition ";" assign ")" block
              | "print" "(" expr ")" ";"
              | "return" expr ";"
              | block

    assign    = NAME "=" expr
    expr      = condition "?" expr ":" expr
              | sum
    condition = sum ("<" | ">" | "<=" | ">=" | "==" | "!=") sum
              | "(" condition ")"
    sum       = term (("+" | "-") term)*
    term      = factor ("*" factor)*
    factor    = NUMBER | NAME | NAME "[" expr "]"
              | NAME "(" (expr ("," expr)*)? ")" | "(" expr ")"

## Rules
- Every program has one `main`, with no parameters. It comes last, after
  all the functions, and the program starts running there.
- A function is defined before it is used, has at most 4 parameters,
  and uses only its own parameters and local variables.
- Functions do not call other functions (one-level calls only).
- `return` ends the function it is in. In `main` it ends the program, and
  its value is not used.
- No negative number literals: write `0 - 5`.
- A comparison is only a condition, not a value: `x = a > b;` is an error.
- `for` starts and updates with a plain variable, not an array element.
- Parser note: `x = (a + 1) * 2;` and `x = (a > b) ? a : b;` both start with `(`.
  The parser reads both the same way, and the semantic pass then rejects a
  comparison used as a value.
