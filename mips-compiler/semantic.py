# Member 4: semantic checks with a symbol table
"""Semantic analysis.

The parser only checks that the program is written in the right shape.
This pass checks that it makes sense: every name is declared before it is
used, arrays and plain variables are used the right way, and functions are
called correctly. It raises CompileError with a line number on the first
problem it finds, and returns the program unchanged when there is none.
"""
from dataclasses import dataclass

from ast_nodes import *
try:
    from errors import CompileError
except ImportError:          # the file may be called error.py
    from error import CompileError


MAX_PARAMETERS = 4          # arguments are passed in $a0-$a3
MAX_INTEGER = 2**31 - 1     # largest value a 32-bit register can hold
COMPARISONS = {"<", ">", "<=", ">=", "==", "!="}


def line_of(node, default="?"):
    """Line of a node. Works even if the AST nodes carry no line number."""
    return getattr(node, "line", 0) or default



# ============================================================
# Symbol table
# ============================================================

@dataclass
class Symbol:
    name: str
    kind: str               # "var", "array" or "param"
    line: int
    size: int = 0           # number of elements, arrays only


@dataclass
class FunctionInfo:
    name: str
    param_count: int
    line: int


class SymbolTable:
    """A stack of scopes. Each block { ... } opens a new scope.

    A name declared in a block is visible inside that block and the blocks
    nested in it, and is forgotten when the block ends.
    """

    def __init__(self):
        self.scopes = []

    def enter_scope(self):
        self.scopes.append({})

    def exit_scope(self):
        self.scopes.pop()

    def declare(self, symbol):
        # The code generator gives each variable one memory label per
        # function, so a name may not be declared again while it is still
        # visible, not even in an inner block.
        existing = self.lookup(symbol.name)
        if existing:
            raise CompileError(
                symbol.line,
                f"'{symbol.name}' is already declared "
                f"(line {existing.line})",
            )
        self.scopes[-1][symbol.name] = symbol

    def lookup(self, name):
        """Return the symbol for name, searching inner scopes first."""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None


# ============================================================
# Checker
# ============================================================

class SemanticChecker:
    def __init__(self):
        self.functions = {}         # name -> FunctionInfo
        self.symbols = SymbolTable()
        self.current_function = None    # FunctionDecl being checked, or None in main

    # ---------------- program and functions ----------------

    def check_program(self, program):
        for function in program.functions:
            self.check_function(function)

        self.current_function = None
        self.symbols.enter_scope()
        self.check_block_body(program.main.body)
        self.symbols.exit_scope()

    def check_function(self, function):
        if function.name in self.functions:
            raise CompileError(
                line_of(function),
                f"function '{function.name}' is already defined "
                f"(line {self.functions[function.name].line})",
            )

        if len(function.parameters) > MAX_PARAMETERS:
            raise CompileError(
                line_of(function),
                f"function '{function.name}' has "
                f"{len(function.parameters)} parameters; "
                f"at most {MAX_PARAMETERS} are allowed",
            )

        # Register the function first, so later functions and main can call
        # it. It is not visible inside its own body (no recursion), because
        # calls inside a function are rejected anyway.
        self.current_function = function
        self.symbols.enter_scope()      # parameters and the body share a scope
        for parameter in function.parameters:
            self.symbols.declare(Symbol(parameter.name, "param", line_of(parameter)))

        self.check_block_body(function.body)
        self.symbols.exit_scope()

        if not contains_return(function.body):
            raise CompileError(
                line_of(function),
                f"function '{function.name}' must return a value",
            )

        self.functions[function.name] = FunctionInfo(
            function.name, len(function.parameters), line_of(function)
        )

    # ---------------- statements ----------------

    def check_block(self, block):
        """A nested block opens its own scope."""
        self.symbols.enter_scope()
        self.check_block_body(block)
        self.symbols.exit_scope()

    def check_block_body(self, block):
        for statement in block.statements:
            self.check_statement(statement)

    def check_statement(self, node):
        if isinstance(node, VariableDecl):
            # Check the initializer before declaring, so `int x = x;` fails.
            if node.initializer is not None:
                self.check_expression(node.initializer)
            self.symbols.declare(Symbol(node.name, "var", line_of(node)))

        elif isinstance(node, ArrayDecl):
            self.symbols.declare(Symbol(node.name, "array", line_of(node), node.size))

        elif isinstance(node, Assignment):
            self.check_assignment(node)

        elif isinstance(node, ArrayAssignment):
            self.expect_array(node.name, line_of(node))
            self.check_index(node.name, node.index)
            self.check_expression(node.expression)

        elif isinstance(node, PrintStatement):
            self.check_expression(node.expression)

        elif isinstance(node, ReturnStatement):
            # Allowed in main too, where it ends the program.
            self.check_expression(node.expression)

        elif isinstance(node, IfStatement):
            self.check_condition(node.condition, line_of(node), "if")
            self.check_block(node.then_block)
            if node.else_block is not None:
                self.check_block(node.else_block)

        elif isinstance(node, WhileStatement):
            self.check_condition(node.condition, line_of(node), "while")
            self.check_block(node.body)

        elif isinstance(node, ForStatement):
            self.check_assignment(node.init)
            self.check_condition(node.condition, line_of(node), "for")
            self.check_assignment(node.update)
            self.check_block(node.body)

        elif isinstance(node, Block):
            self.check_block(node)

        else:
            raise CompileError(line_of(node), f"unknown statement {type(node).__name__}")

    def check_assignment(self, node):
        symbol = self.expect_declared(node.name, line_of(node))
        if symbol.kind == "array":
            raise CompileError(
                line_of(node),
                f"array '{node.name}' used without an index",
            )
        self.check_expression(node.expression)

    def check_condition(self, condition, line, keyword):
        # The code generator branches on a comparison, so `if (x)` is not allowed.
        if not (isinstance(condition, BinaryOp) and condition.operator in COMPARISONS):
            raise CompileError(
                line_of(condition, line),
                f"the condition of '{keyword}' must be a comparison "
                f"(<, >, <=, >=, ==, !=)",
            )
        # CHANGED: check the two sides, not the comparison itself
        # (check_expression now rejects a comparison used as a value).
        self.check_expression(condition.left)
        self.check_expression(condition.right)

    # ---------------- expressions ----------------

    def check_expression(self, node):
        if isinstance(node, IntegerLiteral):
            # MARS does not complain about a bigger number, it silently
            # keeps the low 32 bits.
            if node.value > MAX_INTEGER:
                raise CompileError(
                    line_of(node), f"number {node.value} does not fit in 32 bits"
                )
            return

        if isinstance(node, Variable):
            symbol = self.expect_declared(node.name, line_of(node))
            if symbol.kind == "array":
                raise CompileError(
                    line_of(node),
                    f"array '{node.name}' used without an index",
                )

        elif isinstance(node, ArrayAccess):
            self.expect_array(node.name, line_of(node))
            self.check_index(node.name, node.index)

        elif isinstance(node, BinaryOp):
            # CHANGED: a comparison is only allowed as a condition.
            if node.operator in COMPARISONS:
                raise CompileError(
                    line_of(node), "a comparison can only be used as a condition"
                )
            self.check_expression(node.left)
            self.check_expression(node.right)

        elif isinstance(node, TernaryOp):
            self.check_condition(node.condition, line_of(node), "?:")
            self.check_expression(node.true_expression)
            self.check_expression(node.false_expression)

        elif isinstance(node, FunctionCall):
            self.check_call(node)

        else:
            raise CompileError(line_of(node), f"unknown expression {type(node).__name__}")

    def check_call(self, node):
        if self.current_function is not None:
            raise CompileError(
                line_of(node),
                f"function '{self.current_function.name}' calls "
                f"'{node.name}': only main may call functions",
            )

        info = self.functions.get(node.name)
        if info is None:
            raise CompileError(line_of(node), f"function '{node.name}' is not defined")

        if len(node.arguments) != info.param_count:
            raise CompileError(
                line_of(node),
                f"function '{node.name}' takes {info.param_count} "
                f"argument(s) but {len(node.arguments)} were given",
            )

        for argument in node.arguments:
            self.check_expression(argument)

    def check_index(self, name, index):
        self.check_expression(index)
        # A constant index can be checked now; others are left to run time.
        if isinstance(index, IntegerLiteral):
            size = self.symbols.lookup(name).size
            if index.value >= size:
                raise CompileError(
                    line_of(index),
                    f"index {index.value} is out of range for "
                    f"array '{name}' of size {size}",
                )

    # ---------------- lookups ----------------

    def expect_declared(self, name, line):
        symbol = self.symbols.lookup(name)
        if symbol is None:
            raise CompileError(line, f"'{name}' is not declared")
        return symbol

    def expect_array(self, name, line):
        symbol = self.expect_declared(name, line)
        if symbol.kind != "array":
            raise CompileError(line, f"'{name}' is not an array")
        return symbol


def contains_return(node):
    """True if a return statement appears anywhere inside node."""
    if isinstance(node, ReturnStatement):
        return True
    if isinstance(node, Block):
        return any(contains_return(s) for s in node.statements)
    if isinstance(node, IfStatement):
        return contains_return(node.then_block) or (
            node.else_block is not None and contains_return(node.else_block)
        )
    if isinstance(node, (WhileStatement, ForStatement)):
        return contains_return(node.body)
    return False


# ============================================================
# Public entry point
# ============================================================

def check(program):
    """Raise CompileError on the first semantic error; return the program."""
    SemanticChecker().check_program(program)
    return program
