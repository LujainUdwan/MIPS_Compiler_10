import pytest

from parser import parse_source
from ast_nodes import (
    Program,
    FunctionDecl,
    MainFunction,
    VariableDecl,
    Assignment,
    BinaryOp,
    IntegerLiteral,
    FunctionCall,
    IfStatement,
    TernaryOp,
)


def test_parses_minimal_main():
    ast = parse_source("""
        int main() {
            return 0;
        }
    """)

    assert isinstance(ast, Program)
    assert isinstance(ast.main, MainFunction)
    assert len(ast.functions) == 0


def test_parses_variable_declaration():
    ast = parse_source("""
        int main() {
            int x = 5;
            return 0;
        }
    """)

    declaration = ast.main.body.statements[0]

    assert isinstance(declaration, VariableDecl)
    assert declaration.name == "x"
    assert declaration.initializer == IntegerLiteral(5)


def test_multiplication_has_higher_precedence_than_addition():
    ast = parse_source("""
        int main() {
            int x;
            x = 2 + 3 * 4;
            return 0;
        }
    """)

    assignment = ast.main.body.statements[1]
    expression = assignment.expression

    assert isinstance(assignment, Assignment)
    assert isinstance(expression, BinaryOp)
    assert expression.operator == "+"
    assert isinstance(expression.right, BinaryOp)
    assert expression.right.operator == "*"


def test_arithmetic_is_left_associative():
    ast = parse_source("""
        int main() {
            int x;
            x = 10 - 3 - 2;
            return 0;
        }
    """)

    expression = ast.main.body.statements[1].expression

    assert isinstance(expression, BinaryOp)
    assert expression.operator == "-"
    assert isinstance(expression.left, BinaryOp)
    assert expression.left.operator == "-"


def test_parses_function_declaration_and_call():
    ast = parse_source("""
        int multiply(int a, int b) {
            return a * b;
        }

        int main() {
            int result;
            result = multiply(5, 3);
            return 0;
        }
    """)

    assert len(ast.functions) == 1
    assert isinstance(ast.functions[0], FunctionDecl)
    assert ast.functions[0].name == "multiply"
    assert len(ast.functions[0].parameters) == 2

    call = ast.main.body.statements[1].expression

    assert isinstance(call, FunctionCall)
    assert call.name == "multiply"
    assert len(call.arguments) == 2


def test_parses_if_else():
    ast = parse_source("""
        int main() {
            if (5 > 3) {
                print(1);
            } else {
                print(0);
            }
            return 0;
        }
    """)

    statement = ast.main.body.statements[0]

    assert isinstance(statement, IfStatement)
    assert statement.else_block is not None


def test_parses_ternary_expression():
    ast = parse_source("""
        int main() {
            int x;
            x = 5 > 3 ? 1 : 0;
            return 0;
        }
    """)

    expression = ast.main.body.statements[1].expression

    assert isinstance(expression, TernaryOp)


def test_rejects_missing_semicolon():
    with pytest.raises(SyntaxError):
        parse_source("""
            int main() {
                int x = 5
                return 0;
            }
        """)


def test_rejects_chained_comparisons():
    with pytest.raises(SyntaxError, match="Chained comparisons"):
        parse_source("""
            int main() {
                if (1 < 2 < 3) {
                    print(1);
                }
                return 0;
            }
        """)