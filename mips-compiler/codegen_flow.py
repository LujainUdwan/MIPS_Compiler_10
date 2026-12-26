# Member 5: conditions, if, while, for, ternary, functions, calls, return
"""Code generation for control flow and functions.

Calling convention:
  - arguments go in $a0-$a3, the result comes back in $v0;
  - the callee copies its parameters into its own memory labels at entry,
    so the body can use $a0 (for print) and the $t registers freely;
  - the caller pushes the $t registers it is still using before `jal`
    and pops them afterwards;
  - the callee saves $ra on the stack.
"""
from ast_nodes import *
from mips import Emitter
import codegen_expr          # use codegen_expr.gen_expr and codegen_expr.gen_stmt

# Branch taken when the comparison is FALSE.
BRANCH_IF_FALSE = {
    "<": "bge",
    ">": "ble",
    "<=": "bgt",
    ">=": "blt",
    "==": "bne",
    "!=": "beq",
}


def function_label(name):
    # A prefix keeps names like `add` or `main` from clashing with
    # instructions or with the main program's label.
    return f"fn_{name}"


def function_end_label(name):
    # Not "fn_<name>_end": that is the label of a function called <name>_end.
    return f"end_{name}"


def gen_branch_false(cond, label, em):
    """Jump to label when the Compare is false."""
    if not (isinstance(cond, BinaryOp) and cond.operator in BRANCH_IF_FALSE):
        raise ValueError("a condition must be a comparison")
    left = codegen_expr.gen_expr(cond.left, em)
    right = codegen_expr.gen_expr(cond.right, em)
    em.emit(BRANCH_IF_FALSE[cond.operator], left, right, label)


def gen_block(block, em):
    for statement in block.statements:
        codegen_expr.gen_stmt(statement, em)


def gen_flow_stmt(node, em):
    """Handle If/While/For/Return."""
    if isinstance(node, IfStatement):
        else_label = em.new_label()
        gen_branch_false(node.condition, else_label, em)
        gen_block(node.then_block, em)
        if node.else_block is None:
            em.label(else_label)
        else:
            end_label = em.new_label()
            em.emit("j", end_label)
            em.label(else_label)
            gen_block(node.else_block, em)
            em.label(end_label)

    elif isinstance(node, WhileStatement):
        top, end = em.new_label(), em.new_label()
        em.label(top)
        em.reset_regs()
        gen_branch_false(node.condition, end, em)
        gen_block(node.body, em)
        em.emit("j", top)
        em.label(end)

    elif isinstance(node, ForStatement):
        top, end = em.new_label(), em.new_label()
        codegen_expr.gen_stmt(node.init, em)
        em.label(top)
        em.reset_regs()
        gen_branch_false(node.condition, end, em)
        gen_block(node.body, em)
        codegen_expr.gen_stmt(node.update, em)
        em.emit("j", top)
        em.label(end)

    elif isinstance(node, ReturnStatement):
        reg = codegen_expr.gen_expr(node.expression, em)
        if em.scope:
            em.emit("move", "$v0", reg)
            em.emit("j", function_end_label(em.scope))
        else:
            # Returning from main just ends the program; the value is not used.
            em.emit("j", "main_exit")

    else:
        raise ValueError(f"unknown statement {type(node).__name__}")


def gen_ternary(node, em):
    """Return the register holding the chosen value."""
    used = len(em.live_regs())
    result = em.new_reg()
    false_label, end_label = em.new_label(), em.new_label()
    gen_branch_false(node.condition, false_label, em)
    value = codegen_expr.gen_expr(node.true_expression, em)
    em.emit("move", result, value)
    em.emit("j", end_label)
    em.label(false_label)
    value = codegen_expr.gen_expr(node.false_expression, em)
    em.emit("move", result, value)
    em.label(end_label)
    em.keep_regs(used + 1)
    return result


def gen_call(node, em):
    """Return the register holding the function's result."""
    saved = em.live_regs()          # values the caller still needs
    arguments = [codegen_expr.gen_expr(arg, em) for arg in node.arguments]

    for reg in saved:
        em.emit("addi", "$sp", "$sp", -4)
        em.emit("sw", reg, "0($sp)")
    for i, reg in enumerate(arguments):
        em.emit("move", f"$a{i}", reg)
    em.emit("jal", function_label(node.name))
    for reg in reversed(saved):
        em.emit("lw", reg, "0($sp)")
        em.emit("addi", "$sp", "$sp", 4)

    em.keep_regs(len(saved))        # the arguments are not needed any more
    result = em.new_reg()
    em.emit("move", result, "$v0")
    return result


def gen_function(node, em):
    em.scope = node.name
    em.label(function_label(node.name))
    em.emit("addi", "$sp", "$sp", -4)
    em.emit("sw", "$ra", "0($sp)")

    for i, parameter in enumerate(node.parameters):
        em.declare_data(em.var(parameter.name))
        em.emit("sw", f"$a{i}", em.var(parameter.name))

    gen_block(node.body, em)

    em.emit("li", "$v0", 0)         # reached only if no return ran
    em.label(function_end_label(node.name))
    em.emit("lw", "$ra", "0($sp)")
    em.emit("addi", "$sp", "$sp", 4)
    em.emit("jr", "$ra")
    em.scope = ""
