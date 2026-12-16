from __future__ import annotations

from dataclasses import dataclass


# ============================================================
# Base classes
# ============================================================

class ASTNode:
    """Base class for every AST node.

    `line` is the source line the node starts on. The parser sets it after
    building the node, so error messages can say where a problem is. It is a
    plain class attribute, not a dataclass field, so it does not change how
    nodes are created or compared (IntegerLiteral(5) == IntegerLiteral(5)).
    """
    line = 0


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