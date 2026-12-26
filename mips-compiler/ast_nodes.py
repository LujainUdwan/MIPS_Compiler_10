from __future__ import annotations

from dataclasses import dataclass, field


# ============================================================
# Base classes
# ============================================================

@dataclass
class ASTNode:
    """Base class for every AST node."""
    # Source line, used in error messages. It is not part of the node's
    # value, so two equal expressions on different lines still compare equal.
    line: int = field(default=0, compare=False, repr=False, kw_only=True)


class Expression(ASTNode):
    """Base class for expressions that produce values."""
    pass


class Statement(ASTNode):
    """Base class for executable statements."""
    pass


# ============================================================
# Program and functions
# ============================================================

@dataclass
class Program(ASTNode):
    functions: list[FunctionDecl]
    main: MainFunction


@dataclass
class Parameter(ASTNode):
    name: str


@dataclass
class FunctionDecl(ASTNode):
    name: str
    parameters: list[Parameter]
    body: Block


@dataclass
class MainFunction(ASTNode):
    body: Block


# ============================================================
# Blocks and statements
# ============================================================

@dataclass
class Block(Statement):
    statements: list[Statement]


@dataclass
class VariableDecl(Statement):
    name: str
    initializer: Expression | None = None


@dataclass
class ArrayDecl(Statement):
    name: str
    size: int


@dataclass
class Assignment(Statement):
    name: str
    expression: Expression


@dataclass
class ArrayAssignment(Statement):
    name: str
    index: Expression
    expression: Expression


@dataclass
class PrintStatement(Statement):
    expression: Expression


@dataclass
class ReturnStatement(Statement):
    expression: Expression


@dataclass
class IfStatement(Statement):
    condition: Expression
    then_block: Block
    else_block: Block | None = None


@dataclass
class WhileStatement(Statement):
    condition: Expression
    body: Block


@dataclass
class ForStatement(Statement):
    init: Assignment
    condition: Expression
    update: Assignment
    body: Block


# ============================================================
# Expressions
# ============================================================

@dataclass
class IntegerLiteral(Expression):
    value: int


@dataclass
class Variable(Expression):
    name: str


@dataclass
class ArrayAccess(Expression):
    name: str
    index: Expression


@dataclass
class FunctionCall(Expression):
    name: str
    arguments: list[Expression]


@dataclass
class BinaryOp(Expression):
    left: Expression
    operator: str
    right: Expression


@dataclass
class TernaryOp(Expression):
    condition: Expression
    true_expression: Expression
    false_expression: Expression