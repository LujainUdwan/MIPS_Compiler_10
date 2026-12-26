import pytest

from lexer import tokenize
from parser import parse
from semantic import check
from codegen_expr import generate


def asm_of(source):
    return generate(check(parse(tokenize(source))))


def code_lines(source):
    """The generated instructions and labels, without indentation."""
    asm = asm_of(source)
    text = asm.split(".globl main\n")[1]
    return [line.strip() for line in text.splitlines() if line.strip()]


def appear_in_order(lines, expected):
    """True if every expected line appears in lines, in this order."""
    position = 0
    for line in lines:
        if position < len(expected) and line == expected[position]:
            position += 1
    return position == len(expected)


def test_main_comes_first_and_ends_with_exit():
    lines = code_lines("int main() { print(1); }")

    assert lines[0] == "main:"
    assert lines[-3:] == ["main_exit:", "li $v0, 10", "syscall"]


def test_data_section_comes_before_text():
    asm = asm_of("int main() { int x = 1; }")

    assert asm.startswith(".data\n")
    assert asm.index(".data") < asm.index(".text")


def test_variable_declaration_with_value():
    asm = asm_of("int main() { int x = 5; }")
    lines = code_lines("int main() { int x = 5; }")

    assert "v_x: .word 0\n" in asm
    assert appear_in_order(lines, ["li $t0, 5", "sw $t0, v_x"])


def test_variable_declaration_without_value_starts_at_zero():
    lines = code_lines("int main() { int x; }")

    assert "sw $zero, v_x" in lines


def test_assignment_loads_and_stores_variables():
    lines = code_lines("int main() { int x = 1; int y; y = x; }")

    assert appear_in_order(lines, ["lw $t0, v_x", "sw $t0, v_y"])


def test_arithmetic_operators():
    lines = code_lines("""
        int main() {
            int x;
            x = 1 + 2 - 3 * 4;
        }
    """)
    operations = [line.split()[0] for line in lines]

    assert "addu" in operations
    assert "subu" in operations
    assert "mul" in operations


def test_multiplication_happens_before_addition():
    lines = code_lines("int main() { print(2 + 3 * 4); }")

    assert appear_in_order(lines, [
        "li $t0, 2",
        "li $t1, 3",
        "li $t2, 4",
        "mul $t1, $t1, $t2",
        "addu $t0, $t0, $t1",
    ])


def test_array_declaration_reserves_one_word_per_element():
    asm = asm_of("int main() { int a[5]; }")

    assert "v_a: .word 0:5\n" in asm


def test_array_write_computes_the_element_address():
    lines = code_lines("int main() { int a[3]; a[1] = 7; }")

    assert appear_in_order(lines, [
        "li $t0, 7",
        "li $t1, 1",
        "sll $t1, $t1, 2",
        "la $t2, v_a",
        "addu $t1, $t1, $t2",
        "sw $t0, 0($t1)",
    ])


def test_array_read_loads_from_the_element_address():
    lines = code_lines("int main() { int a[3]; print(a[2]); }")

    assert appear_in_order(lines, [
        "li $t0, 2",
        "sll $t0, $t0, 2",
        "la $t1, v_a",
        "addu $t0, $t0, $t1",
        "lw $t0, 0($t0)",
    ])


def test_print_writes_the_number_then_a_newline():
    lines = code_lines("int main() { print(9); }")

    assert appear_in_order(lines, [
        "li $t0, 9",
        "move $a0, $t0",
        "li $v0, 1",
        "syscall",
        "li $a0, 10",
        "li $v0, 11",
        "syscall",
    ])


@pytest.mark.parametrize("operator, branch", [
    ("<", "bge"),
    (">", "ble"),
    ("<=", "bgt"),
    (">=", "blt"),
    ("==", "bne"),
    ("!=", "beq"),
])
def test_each_comparison_branches_when_false(operator, branch):
    lines = code_lines(f"int main() {{ int x = 1; if (x {operator} 2) {{ print(x); }} }}")

    assert f"{branch} $t0, $t1, L1" in lines


def test_if_without_else():
    lines = code_lines("int main() { int x = 1; if (x < 2) { print(x); } }")

    assert appear_in_order(lines, ["bge $t0, $t1, L1", "syscall", "L1:"])
    assert not any(line.startswith("j ") for line in lines)


def test_if_else_jumps_over_the_else_block():
    lines = code_lines("""
        int main() {
            int x = 1;
            if (x < 2) { print(1); } else { print(2); }
        }
    """)

    assert appear_in_order(lines, [
        "bge $t0, $t1, L1",
        "li $t0, 1",
        "j L2",
        "L1:",
        "li $t0, 2",
        "L2:",
    ])


def test_while_loop_checks_condition_and_jumps_back():
    lines = code_lines("""
        int main() {
            int i = 0;
            while (i < 3) { i = i + 1; }
        }
    """)

    assert appear_in_order(lines, [
        "L1:",
        "bge $t0, $t1, L2",
        "sw $t0, v_i",
        "j L1",
        "L2:",
    ])


def test_for_loop_runs_init_once_and_update_every_time():
    lines = code_lines("""
        int main() {
            int i;
            for (i = 0; i < 3; i = i + 1) { print(i); }
        }
    """)

    assert appear_in_order(lines, [
        "li $t0, 0",
        "sw $t0, v_i",          # init, before the loop label
        "L1:",
        "bge $t0, $t1, L2",
        "li $v0, 1",            # body
        "addu $t0, $t0, $t1",   # update, after the body
        "j L1",
        "L2:",
    ])


def test_ternary_puts_either_value_in_one_register():
    lines = code_lines("""
        int main() {
            int x = 1;
            int m;
            m = (x > 0) ? 4 : 5;
        }
    """)

    assert appear_in_order(lines, [
        "ble $t1, $t2, L1",
        "li $t3, 4",
        "move $t0, $t3",
        "j L2",
        "L1:",
        "li $t4, 5",
        "move $t0, $t4",
        "L2:",
        "sw $t0, v_m",
    ])


def test_function_saves_ra_and_copies_parameters():
    source = """
        int add(int a, int b) { return a + b; }
        int main() { print(add(1, 2)); }
    """
    asm = asm_of(source)
    lines = code_lines(source)

    assert "f3_add_a: .word 0" in asm
    assert "f3_add_b: .word 0" in asm
    assert appear_in_order(lines, [
        "fn_add:",
        "addi $sp, $sp, -4",
        "sw $ra, 0($sp)",
        "sw $a0, f3_add_a",
        "sw $a1, f3_add_b",
    ])
    assert lines[-4:] == [
        "end_add:",
        "lw $ra, 0($sp)",
        "addi $sp, $sp, 4",
        "jr $ra",
    ]


def test_return_puts_the_value_in_v0():
    lines = code_lines("""
        int one(int a) { return 1; }
        int main() { print(one(5)); }
    """)

    assert appear_in_order(lines, ["li $t0, 1", "move $v0, $t0", "j end_one"])


def test_return_in_main_jumps_to_the_exit():
    lines = code_lines("int main() { print(1); return 0; print(2); }")

    assert appear_in_order(lines, ["syscall", "j main_exit", "li $t0, 2", "main_exit:"])


def test_function_call_passes_arguments_and_reads_v0():
    lines = code_lines("""
        int add(int a, int b) { return a + b; }
        int main() { print(add(1, 2)); }
    """)

    assert appear_in_order(lines, [
        "li $t0, 1",
        "li $t1, 2",
        "move $a0, $t0",
        "move $a1, $t1",
        "jal fn_add",
        "move $t0, $v0",
    ])


def test_call_saves_registers_still_in_use():
    lines = code_lines("""
        int f(int a) { return a; }
        int main() {
            int x = 2;
            print(x * 3 + f(x));
        }
    """)

    # x * 3 is in $t0 during the call, so it is pushed and popped around it.
    assert appear_in_order(lines, [
        "mul $t0, $t0, $t1",
        "sw $t0, 0($sp)",
        "jal fn_f",
        "lw $t0, 0($sp)",
        "addu $t0, $t0, $t1",
    ])


def test_same_name_in_main_and_function_uses_different_labels():
    asm = asm_of("""
        int f(int x) { return x; }
        int main() { int x = 1; print(f(x)); }
    """)

    assert "v_x: .word 0" in asm
    assert "f1_f_x: .word 0" in asm


def test_names_like_instructions_get_a_prefix():
    lines = code_lines("""
        int add(int a, int b) { return a + b; }
        int main() { int sw = 1; print(add(sw, 2)); }
    """)

    assert "fn_add:" in lines
    assert "sw $t0, v_sw" in lines
    assert "add:" not in lines


def test_sibling_blocks_reserve_the_largest_array():
    asm = asm_of("""
        int main() {
            { int z[2]; }
            { int z[6]; }
        }
    """)

    assert "v_z: .word 0:6\n" in asm


def test_long_expression_reuses_registers():
    lines = code_lines("""
        int main() {
            int a[2];
            print(a[0] + a[1] + a[0] + a[1] + a[0] + a[1] + a[0] + a[1]);
        }
    """)

    # Each term is added as soon as it is loaded, so $t0-$t2 are enough.
    assert not any("$t3" in line for line in lines)


def test_function_named_like_an_end_label():
    lines = code_lines("""
        int add(int a) { return a; }
        int add_end(int a) { return a + 1; }
        int main() { print(add(1) + add_end(1)); }
    """)
    labels = [line for line in lines if line.endswith(":")]

    assert len(labels) == len(set(labels))
