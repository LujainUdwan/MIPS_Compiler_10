"""Constant folding: work out constant expressions at compile time."""
from ast_nodes import *


def wrap32(value):
    """Keep value in the signed 32-bit range, as a MIPS register does."""
    value = value & 0xFFFFFFFF
    if value >= 2**31:
        value = value - 2**32
    return value


class ConstantFolder:
    def __init__(self):
        self.folded = 0         # metric: number of operations folded



    def fold(self, node):
        """Return the simplified version of an expression."""
        if isinstance(node, BinaryOp):
            node.left = self.fold(node.left)
            node.right = self.fold(node.right)
            if isinstance(node.left, IntegerLiteral) and isinstance(node.right, IntegerLiteral):
                return self.compute(node)

        elif isinstance(node, ArrayAccess):
            node.index = self.fold(node.index)

        elif isinstance(node, FunctionCall):
            node.arguments = [self.fold(argument) for argument in node.arguments]

        elif isinstance(node, TernaryOp):
            node.condition = self.fold(node.condition)
            node.true_expression = self.fold(node.true_expression)
            node.false_expression = self.fold(node.false_expression)

        return node

    def compute(self, node):
        """Both sides are numbers: replace the operation with its result."""
        a = node.left.value
        b = node.right.value

        if node.operator == "+":
            result = a + b
        elif node.operator == "-":
            result = a - b
        elif node.operator == "*":
            result = a * b
        else:
            return node         # a comparison: the code generator needs it

        self.folded += 1
        return IntegerLiteral(wrap32(result), line=node.line)
      
    def visit(self, node):
        """Fold every expression inside a statement."""
        if isinstance(node, Block):
            for statement in node.statements:
                self.visit(statement)

        elif isinstance(node, VariableDecl):
            if node.initializer is not None:
                node.initializer = self.fold(node.initializer)

        elif isinstance(node, (Assignment, PrintStatement, ReturnStatement)):
            node.expression = self.fold(node.expression)

        elif isinstance(node, ArrayAssignment):
            node.index = self.fold(node.index)
            node.expression = self.fold(node.expression)

        elif isinstance(node, IfStatement):
            node.condition = self.fold(node.condition)
            self.visit(node.then_block)
            if node.else_block is not None:
                self.visit(node.else_block)

        elif isinstance(node, WhileStatement):
            node.condition = self.fold(node.condition)
            self.visit(node.body)

        elif isinstance(node, ForStatement):
            self.visit(node.init)
            node.condition = self.fold(node.condition)
            self.visit(node.update)
            self.visit(node.body)      
            
            
            
            
            
def fold_constants(program):
    """Run constant folding on the whole program."""
    folder = ConstantFolder()
    for function in program.functions:
        folder.visit(function.body)
    folder.visit(program.main.body)
    print(f"cf: {folder.folded} operations folded")
    return program            