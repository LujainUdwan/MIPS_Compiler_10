# Member 3: expressions, variables, arrays, assignment, print, .data section
"""Code generation, part 1.

Baseline rule: every variable lives in memory. Each statement loads what it
needs with lw, computes in $t registers, and stores the result with sw.
Constants are loaded with li.

Registers are used like a stack: an expression's result goes in the lowest
register it used, and the registers above it are freed. The counter is reset
at the start of every statement.
"""
from ast_nodes import *
from mips import Emitter
import codegen_flow
from optimizations import sr


ARITHMETIC = {"+": "add", "-": "sub", "*": "mul"}
# A comparison used as a value gives 1 (true) or 0 (false).
SET_ON = {"<": "slt", ">": "sgt", "<=": "sle", ">=": "sge", "==": "seq", "!=": "sne"}


def generate(program, opts=()):
    """Program -> complete .asm text."""
    data, code = build(program, opts)
    return render(data, code)


def build(program, opts=()):
    """Program -> (.data lines, list of Instr/Label).

    Kept separate from render() so passes that work on MIPS code
    (peephole, jump threading, load/store) can rewrite the list first.
    """
    em = Emitter()
    em.opts = set(opts)
    em.stats = {}

    data = []
    em.scope = ""
    collect_data(program.main.body, em, data)
    for function in program.functions:
        em.scope = function.name
        for parameter in function.parameters:
            add_word(data, em.var(parameter.name))
        collect_data(function.body, em, data)

    # main comes first: MARS starts running at the top of .text.
    em.scope = ""
    em.label("main")
    for statement in program.main.body.statements:
        gen_stmt(statement, em)
    codegen_flow.gen_exit(em)

    for function in program.functions:
        codegen_flow.gen_function(function, em)

    return data, em.code


def render(data, code):
    lines = [".data"]
    lines += data
    lines += ["", ".text", ".globl main"]
    lines += [str(item) for item in code]
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------
# .data section
# ------------------------------------------------------------

def add_word(data, label, count=1):
    line = f"{label}: .word 0" if count == 1 else f"{label}: .word 0:{count}"
    if line not in data:        # sibling blocks may declare the same name
        data.append(line)


def collect_data(node, em, data):
    """Reserve memory for every variable and array declared inside node."""
    if isinstance(node, Block):
        for statement in node.statements:
            collect_data(statement, em, data)
    elif isinstance(node, VariableDecl):
        add_word(data, em.var(node.name))
    elif isinstance(node, ArrayDecl):
        add_word(data, em.var(node.name), node.size)
    elif isinstance(node, IfStatement):
        collect_data(node.then_block, em, data)
        if node.else_block is not None:
            collect_data(node.else_block, em, data)
    elif isinstance(node, (WhileStatement, ForStatement)):
        collect_data(node.body, em, data)


# ------------------------------------------------------------
# Expressions
# ------------------------------------------------------------

def gen_expr(node, em):
    """Emit code for an expression; return the register with the result."""
    if isinstance(node, IntegerLiteral):
        reg = em.new_reg()
        em.emit("li", reg, node.value)
        return reg

    if isinstance(node, Variable):
        reg = em.new_reg()
        em.emit("lw", reg, em.var(node.name))
        return reg

    if isinstance(node, ArrayAccess):
        address = gen_address(node.name, node.index, em)
        em.emit("lw", address, f"0({address})")
        return address

    if isinstance(node, BinaryOp):
        if node.operator == "*" and "sr" in em.opts:
            reg = sr.reduce_multiply(node, em, gen_expr)
            if reg is not None:
                return reg

        left = gen_expr(node.left, em)
        right = gen_expr(node.right, em)
        op = ARITHMETIC.get(node.operator) or SET_ON[node.operator]
        em.emit(op, left, left, right)
        em.free_after(left)
        return left

    if isinstance(node, TernaryOp):
        return codegen_flow.gen_ternary(node, em)

    if isinstance(node, FunctionCall):
        return codegen_flow.gen_call(node, em)

    raise ValueError(f"unknown expression {type(node).__name__}")


def gen_address(name, index, em):
    """Return a register holding the address of name[index]."""
    reg = gen_expr(index, em)
    em.emit("sll", reg, reg, 2)         # index * 4 bytes per word
    base = em.new_reg()
    em.emit("la", base, em.var(name))
    em.emit("add", reg, reg, base)
    em.free_after(reg)
    return reg


# ------------------------------------------------------------
# Statements
# ------------------------------------------------------------

def gen_stmt(node, em):
    """Handle declarations, assignments, print and blocks; pass the rest on."""
    em.reset_regs()

    if isinstance(node, VariableDecl):
        if node.initializer is not None:
            reg = gen_expr(node.initializer, em)
            em.emit("sw", reg, em.var(node.name))

    elif isinstance(node, ArrayDecl):
        pass                                # memory is reserved in .data

    elif isinstance(node, Assignment):
        reg = gen_expr(node.expression, em)
        em.emit("sw", reg, em.var(node.name))

    elif isinstance(node, ArrayAssignment):
        address = gen_address(node.name, node.index, em)
        value = gen_expr(node.expression, em)
        em.emit("sw", value, f"0({address})")

    elif isinstance(node, PrintStatement):
        reg = gen_expr(node.expression, em)
        em.emit("move", "$a0", reg)
        em.emit("li", "$v0", 1)             # syscall 1: print integer
        em.emit("syscall")
        em.emit("li", "$a0", 10)            # '\n'
        em.emit("li", "$v0", 11)            # syscall 11: print character
        em.emit("syscall")

    elif isinstance(node, Block):
        for statement in node.statements:
            gen_stmt(statement, em)

    else:
        codegen_flow.gen_flow_stmt(node, em)
