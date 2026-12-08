# Member 4: expressions, variables, arrays, assignment, print, .data section
from ast_nodes import *
from mips import Emitter
import codegen_flow

def generate(program):
    """Program -> complete .asm text."""
    raise NotImplementedError("code generation")

def gen_expr(node, em):
    """Emit code for Num/Var/ArrayRef/BinOp; return the register with the result.
    Pass Call and Ternary to codegen_flow."""
    raise NotImplementedError("gen_expr")

def gen_stmt(node, em):
    """Handle VarDecl/ArrayDecl/Assign/Print; pass the rest to codegen_flow."""
    raise NotImplementedError("gen_stmt")
