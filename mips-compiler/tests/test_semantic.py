import pytest

from errors import CompileError
from lexer import tokenize
from parser import parse
from semantic import check


def check_source(source):
    return check(parse(tokenize(source)))


def test_valid_program_passes():
    source = """
    int add(int a, int b) { return a + b; }
    int main() {
        int x = 3;
        print(add(x, 2));
    }
    """
    program = parse(tokenize(source))
    assert check(program) is program


def test_undeclared_variable_fails():
    with pytest.raises(CompileError, match="not declared"):
        check_source("int main() { print(x); }")


def test_return_in_main_passes():
    check_source("int main() { return 0; }")


def test_return_in_main_checks_its_value():
    with pytest.raises(CompileError, match="'x' is not declared"):
        check_source("int main() { return x; }")


def test_wrong_function_argument_count_fails():
    source = """
    int one(int x) { return x; }
    int main() { print(one(1, 2)); }
    """
    with pytest.raises(CompileError, match="takes 1 argument"):
        check_source(source)


def test_array_index_out_of_range_fails():
    source = "int main() { int values[2]; print(values[2]); }"
    with pytest.raises(CompileError, match="out of range"):
        check_source(source)


def test_array_without_index_fails():
    source = "int main() { int values[2]; print(values); }"
    with pytest.raises(CompileError, match="used without an index"):
        check_source(source)


def test_scalar_used_as_array_fails():
    source = "int main() { int value = 1; print(value[0]); }"
    with pytest.raises(CompileError, match="is not an array"):
        check_source(source)
