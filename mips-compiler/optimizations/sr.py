# Member 3: strength reduction (--opt sr)
"""Replace multiplication by a power of two with a left shift.

    x * 8   baseline:  lw $t0, x / li $t1, 8 / mul $t0, $t0, $t1
            with sr:   lw $t0, x / sll $t0, $t0, 3

Safe because, for 32-bit integers, x << k and x * 2**k give the same bits,
including for negative x and on overflow (both keep the low 32 bits).

This is a code generator choice: codegen_expr calls reduce_multiply() for
every '*' when the flag is on, and falls back to mul when it returns None.
"""
from ast_nodes import IntegerLiteral


def shift_amount(node):
    """k if node is the constant 2**k with k >= 1, else None."""
    if isinstance(node, IntegerLiteral):
        value = node.value
        if value >= 2 and value & (value - 1) == 0:
            return value.bit_length() - 1
    return None


def reduce_multiply(node, em, gen_expr):
    """Emit a shift for x * 2**k or 2**k * x and return the result register.

    Return None, emitting nothing, when neither side is a power of two.
    """
    k = shift_amount(node.right)
    other = node.left
    if k is None:
        k = shift_amount(node.left)
        other = node.right
    if k is None:
        return None

    reg = gen_expr(other, em)
    em.emit("sll", reg, reg, k)
    em.stats["sr_replaced"] = em.stats.get("sr_replaced", 0) + 1
    return reg
