# Member 5: conditions, if, while, for, ternary, functions, calls, return
from ast_nodes import *
from mips import Emitter
import codegen_expr          # use codegen_expr.gen_expr and codegen_expr.gen_stmt

def gen_branch_false(cond, label, em):
    """Jump to label when the Compare is false."""
    raise NotImplementedError("gen_branch_false")

def gen_flow_stmt(node, em):
    """Handle If/While/For/Return."""
    raise NotImplementedError("gen_flow_stmt")

def gen_ternary(node, em):
    """Return the register holding the chosen value."""
    raise NotImplementedError("gen_ternary")

def gen_call(node, em):
    """Return the register holding the function's result."""
    raise NotImplementedError("gen_call")

def gen_function(node, em):
    raise NotImplementedError("gen_function")
