# Member 1
import argparse, sys
from errors import CompileError
from lexer import tokenize
from parser import parse
from semantic import check
from codegen_expr import generate
from optimizations.cf import fold_constants

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--opt", default="none", choices=["none", "cf"])  # add flags in Part 2
    args = ap.parse_args()
    try:
        with open(args.source) as f:
            program = parse(tokenize(f.read()))
        check(program)
        if args.opt == "cf":
            program = fold_constants(program)
        asm = generate(program)
    # The lexer and parser raise SyntaxError; RuntimeError means an expression
    # needed more than the ten $t registers.
    except (CompileError, SyntaxError, RuntimeError, OSError) as e:
        sys.exit(f"error: {e}")
    with open(args.output, "w") as f:
        f.write(asm)

if __name__ == "__main__":
    main()
