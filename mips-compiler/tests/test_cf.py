"""Tests for constant folding (optimizations/cf.py)."""
import os
import subprocess
from pathlib import Path

import pytest

from ast_nodes import BinaryOp, IntegerLiteral
from codegen_expr import generate
from lexer import tokenize
from optimizations.cf import fold_constants, wrap32
from parser import parse
from semantic import check
from test_samples import EXPECTED

SAMPLES = Path(__file__).parent.parent / "samples"
MARS_JAR = os.environ.get("MARS_JAR")


def fold_value(expression):
    """Fold `int y = <expression>;` and return the resulting expression."""
    source = "int main() { int x = 1; int y = " + expression + "; }"
    program = fold_constants(check(parse(tokenize(source))))
    return program.main.body.statements[1].initializer


@pytest.mark.parametrize("expression, value", [
    ("4 * 5 + 2", 22),
    ("(1 + 2) * (3 + 4)", 21),
    ("10 - 3 - 2", 5),
    ("0 - 5", -5),
    ("7", 7),
])
def test_constant_expression_becomes_one_number(expression, value):
    assert fold_value(expression) == IntegerLiteral(value)


def test_result_wraps_to_32_bits_like_mips():
    assert wrap32(2**31) == -2**31
    assert fold_value("2147483647 + 1") == IntegerLiteral(-2**31)
    assert fold_value("65536 * 65536") == IntegerLiteral(0)


def test_expression_with_a_variable_is_folded_only_in_part():
    result = fold_value("x + 2 * 3")

    assert isinstance(result, BinaryOp)
    assert result.right == IntegerLiteral(6)


def test_x_plus_2_plus_3_is_not_folded():
    # It is read as (x + 2) + 3, so no operation has two constants.
    result = fold_value("x + 2 + 3")

    assert result.right == IntegerLiteral(3)
    assert result.left.right == IntegerLiteral(2)


def test_comparison_is_kept():
    # The code generator needs a comparison to branch on.
    source = "int main() { if (1 + 1 < 2 + 2) { print(1); } }"
    program = fold_constants(check(parse(tokenize(source))))
    condition = program.main.body.statements[0].condition

    assert condition == BinaryOp(IntegerLiteral(2), "<", IntegerLiteral(4))


@pytest.mark.parametrize("number", [11, 12])
def test_cf_output_file_is_up_to_date(number):
    source = (SAMPLES / f"sample{number}.txt").read_text()
    saved = (SAMPLES / f"sample{number}_output_cf.asm").read_text()

    assert generate(fold_constants(check(parse(tokenize(source))))) == saved


@pytest.mark.skipif(not MARS_JAR, reason="MARS_JAR is not set")
@pytest.mark.parametrize("number", EXPECTED)
def test_folded_program_prints_the_same_in_mars(number, tmp_path):
    source = (SAMPLES / f"sample{number}.txt").read_text()
    asm_file = tmp_path / "folded.asm"
    asm_file.write_text(generate(fold_constants(check(parse(tokenize(source))))))
    result = subprocess.run(
        ["java", "-jar", MARS_JAR, "nc", "sm", "ae2", "se3", "100000", str(asm_file)],
        capture_output=True, text=True,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert [int(value) for value in result.stdout.split()] == EXPECTED[number]
