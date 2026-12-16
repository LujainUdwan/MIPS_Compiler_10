# Member 3: conditions, if, while, for, ternary, functions, calls, return
from ast_nodes import *
from mips import Emitter
import codegen_expr          # use codegen_expr.gen_expr and codegen_expr.gen_stmt


# Branch taken when the comparison is FALSE (the opposite test).
BRANCH_IF_FALSE = {
    "<": "bge", ">": "ble", "<=": "bgt",
    ">=": "blt", "==": "bne", "!=": "beq",
}


def function_label(name):
    return f"fn_{name}"


def gen_branch_false(cond, label, em):
    """Jump to label when the comparison is false."""
    left = codegen_expr.gen_expr(cond.left, em)
    right = codegen_expr.gen_expr(cond.right, em)
    em.emit(BRANCH_IF_FALSE[cond.operator], left, right, label)


def gen_flow_stmt(node, em):
    """Handle If/While/For/Return."""
    if isinstance(node, IfStatement):
        end = em.new_label()
        if node.else_block is None:
            gen_branch_false(node.condition, end, em)
            codegen_expr.gen_stmt(node.then_block, em)
        else:
            otherwise = em.new_label()
            gen_branch_false(node.condition, otherwise, em)
            codegen_expr.gen_stmt(node.then_block, em)
            em.emit("j", end)
            em.label(otherwise)
            codegen_expr.gen_stmt(node.else_block, em)
        em.label(end)

    elif isinstance(node, WhileStatement):
        start, end = em.new_label(), em.new_label()
        em.label(start)
        gen_branch_false(node.condition, end, em)
        codegen_expr.gen_stmt(node.body, em)
        em.emit("j", start)
        em.label(end)

    elif isinstance(node, ForStatement):
        start, end = em.new_label(), em.new_label()
        codegen_expr.gen_stmt(node.init, em)
        em.label(start)
        em.reset_regs()
        gen_branch_false(node.condition, end, em)
        codegen_expr.gen_stmt(node.body, em)
        codegen_expr.gen_stmt(node.update, em)
        em.emit("j", start)
        em.label(end)

    elif isinstance(node, ReturnStatement):
        reg = codegen_expr.gen_expr(node.expression, em)
        if em.scope:                        # inside a function
            em.emit("move", "$v0", reg)
            em.emit("jr", "$ra")
        else:                               # return in main ends the program
            gen_exit(em)

    else:
        raise ValueError(f"unknown statement {type(node).__name__}")


def gen_ternary(node, em):
    """Return the register holding the chosen value."""
    result = em.new_reg()
    otherwise, end = em.new_label(), em.new_label()

    gen_branch_false(node.condition, otherwise, em)
    value = codegen_expr.gen_expr(node.true_expression, em)
    em.emit("move", result, value)
    em.free_after(result)
    em.emit("j", end)

    em.label(otherwise)
    value = codegen_expr.gen_expr(node.false_expression, em)
    em.emit("move", result, value)
    em.free_after(result)

    em.label(end)
    return result


def gen_call(node, em):
    """Return the register holding the function's result.

    Functions are leaves (they call nothing), so they keep their variables
    in memory and need no stack frame. The caller only has to save the $t
    registers it is still using, because the function will overwrite them.
    """
    saved = em.live_regs()

    arguments = [codegen_expr.gen_expr(arg, em) for arg in node.arguments]
    for i, reg in enumerate(arguments):
        em.emit("move", f"$a{i}", reg)

    if saved:
        em.emit("addi", "$sp", "$sp", -4 * len(saved))
        for i, reg in enumerate(saved):
            em.emit("sw", reg, f"{4 * i}($sp)")

    em.emit("jal", function_label(node.name))

    if saved:
        for i, reg in enumerate(saved):
            em.emit("lw", reg, f"{4 * i}($sp)")
        em.emit("addi", "$sp", "$sp", 4 * len(saved))

    em.reset_regs()
    for _ in saved:                         # keep the saved registers reserved
        em.new_reg()
    result = em.new_reg()
    em.emit("move", result, "$v0")
    return result


def gen_function(node, em):
    em.scope = node.name
    em.label(function_label(node.name))

    # Copy the arguments into the parameters' memory.
    for i, parameter in enumerate(node.parameters):
        em.emit("sw", f"$a{i}", em.var(parameter.name))

    for statement in node.body.statements:
        codegen_expr.gen_stmt(statement, em)

    # Safety net if the end of the body is reached without a return.
    em.emit("li", "$v0", 0)
    em.emit("jr", "$ra")


def gen_exit(em):
    em.emit("li", "$v0", 10)                # syscall 10: exit
    em.emit("syscall")
