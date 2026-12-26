# Member 4: expressions, variables, arrays, assignment, print, .data section
"""Code generation for expressions and simple statements.

Every variable, parameter and array lives at a fixed memory label in the
.data section (see Emitter.var). Expressions are evaluated into $t
registers, which are handed out fresh for each statement.
"""
from ast_nodes import *
from mips import Emitter
import codegen_flow

ARITHMETIC = {"+": "addu", "-": "subu", "*": "mul"}


def generate(program):
    """Program -> complete .asm text."""
    em = Emitter()

    # main comes first: MARS starts running at the top of .text.
    em.scope = ""
    em.label("main")
    for statement in program.main.body.statements:
        gen_stmt(statement, em)
    em.label("main_exit")
    em.emit("li", "$v0", 10)            # exit
    em.emit("syscall")

    for function in program.functions:
        codegen_flow.gen_function(function, em)

    lines = [".data"]
    for label, words in em.data.items():
        value = "0" if words == 1 else f"0:{words}"
        lines.append(f"{label}: .word {value}")
    lines.append("")
    lines.append(".text")
    lines.append(".globl main")
    lines.extend(str(item) for item in em.code)
    return "\n".join(lines) + "\n"


def gen_expr(node, em):
    """Emit code for Num/Var/ArrayRef/BinOp; return the register with the result.
    Pass Call and Ternary to codegen_flow.

    The result is always in the first register that was free on entry, and
    the other registers used on the way are free again on return."""
    used = len(em.live_regs())

    if isinstance(node, IntegerLiteral):
        reg = em.new_reg()
        em.emit("li", reg, node.value)
        return reg

    if isinstance(node, Variable):
        reg = em.new_reg()
        em.emit("lw", reg, em.var(node.name))
        return reg

    if isinstance(node, ArrayAccess):
        address = element_address(node.name, node.index, em)
        em.emit("lw", address, f"0({address})")
        em.keep_regs(used + 1)
        return address

    if isinstance(node, BinaryOp):
        if node.operator not in ARITHMETIC:
            raise ValueError(f"operator {node.operator!r} is not allowed in a value")
        left = gen_expr(node.left, em)
        right = gen_expr(node.right, em)
        em.emit(ARITHMETIC[node.operator], left, left, right)
        em.keep_regs(used + 1)
        return left

    if isinstance(node, FunctionCall):
        return codegen_flow.gen_call(node, em)

    if isinstance(node, TernaryOp):
        return codegen_flow.gen_ternary(node, em)

    raise ValueError(f"unknown expression {type(node).__name__}")


def element_address(name, index, em):
    """Return a register holding the address of name[index]."""
    reg = gen_expr(index, em)
    base = em.new_reg()
    em.emit("sll", reg, reg, 2)                 # index * 4 bytes
    em.emit("la", base, em.var(name))
    em.emit("addu", reg, reg, base)
    return reg


def gen_stmt(node, em):
    """Handle VarDecl/ArrayDecl/Assign/Print; pass the rest to codegen_flow."""
    em.reset_regs()

    if isinstance(node, VariableDecl):
        em.declare_data(em.var(node.name))
        if node.initializer is not None:
            reg = gen_expr(node.initializer, em)
            em.emit("sw", reg, em.var(node.name))
        else:
            em.emit("sw", "$zero", em.var(node.name))

    elif isinstance(node, ArrayDecl):
        em.declare_data(em.var(node.name), node.size)

    elif isinstance(node, Assignment):
        reg = gen_expr(node.expression, em)
        em.emit("sw", reg, em.var(node.name))

    elif isinstance(node, ArrayAssignment):
        value = gen_expr(node.expression, em)
        address = element_address(node.name, node.index, em)
        em.emit("sw", value, f"0({address})")

    elif isinstance(node, PrintStatement):
        reg = gen_expr(node.expression, em)
        em.emit("move", "$a0", reg)
        em.emit("li", "$v0", 1)             # print integer
        em.emit("syscall")
        em.emit("li", "$a0", 10)            # then a newline
        em.emit("li", "$v0", 11)
        em.emit("syscall")

    elif isinstance(node, Block):
        for statement in node.statements:
            gen_stmt(statement, em)

    else:
        codegen_flow.gen_flow_stmt(node, em)
