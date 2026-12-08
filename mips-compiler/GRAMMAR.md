# Grammar (draft: agree on it as a group)

`*` means repeated, `?` means optional, `|` means "or".

    program   = (function | statement)*
    function  = "int" NAME "(" params? ")" block
    params    = "int" NAME ("," "int" NAME)*
    block     = "{" statement* "}"

    statement = "int" NAME ("=" value)? ";"
              | "int" NAME "[" NUMBER "]" ";"
              | assign ";"
              | "if" "(" condition ")" block ("else" block)?
              | "while" "(" condition ")" block
              | "for" "(" assign ";" condition ";" assign ")" block
              | "print" "(" expr ")" ";"
              | "return" expr ";"

    assign    = NAME ("[" expr "]")? "=" value
    value     = "(" condition ")" "?" expr ":" expr
              | expr
    condition = expr ("<" | ">" | "<=" | ">=" | "==" | "!=") expr
    expr      = term (("+" | "-") term)*
    term      = factor ("*" factor)*
    factor    = NUMBER | NAME | NAME "[" expr "]"
              | NAME "(" (expr ("," expr)*)? ")" | "(" expr ")"

## Rules
- Top-level statements are the main program.
- A function is defined before it is used, has at most 4 parameters,
  and uses only its own parameters and local variables.
- Functions do not call other functions (one-level calls only).
- `return` is allowed only inside a function.
- No negative number literals: write `0 - 5`.
- Parser note: `x = (a + 1) * 2;` and `x = (a > b) ? a : b;` both start with `(`.
  Try one form, and go back to the saved position if it does not fit.
