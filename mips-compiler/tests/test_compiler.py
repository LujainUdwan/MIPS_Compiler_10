import sys

import pytest

import compiler


def run_compiler(monkeypatch, tmp_path, source):
    """Run compiler.py on source, as from the command line; return the output path."""
    source_path = tmp_path / "program.txt"
    output_path = tmp_path / "program.asm"
    source_path.write_text(source)
    monkeypatch.setattr(
        sys, "argv", ["compiler.py", str(source_path), "-o", str(output_path)]
    )
    compiler.main()
    return output_path


def test_valid_program_writes_the_asm_file(monkeypatch, tmp_path):
    output = run_compiler(monkeypatch, tmp_path, "int main() { print(5); }")
    asm = output.read_text()

    assert asm.startswith(".data\n")
    assert "main:" in asm


@pytest.mark.parametrize("source, message", [
    # lexer
    ("int main() { int x @; }", "Unexpected character '@' at line 1"),
    # parser
    ("int main() {\n int x = 5\n}", "Expected SEMICOLON, got RBRACE"),
    ("int main() { print(1);", "Expected '}' to close block"),
    ("int f() { return 1; }", "at line 1"),
    ("int main() { int a[0]; }", "Array size must be positive"),
    ("int main() { if (1 < 2 < 3) { print(1); } }", "Chained comparisons"),
    ("int main() {\n int a[2]; int i;\n for (a[0] = 1; i < 2; i = i + 1) { }\n}",
     "not allowed in for initialization at line 3"),
    # semantic: variables
    ("int main() {\n int x = 1;\n y = x;\n}", "line 3: 'y' is not declared"),
    ("int main() { int x = x; }", "'x' is not declared"),
    ("int main() { { int x = 1; } print(x); }", "'x' is not declared"),
    ("int main() {\n int x;\n int x;\n}", "line 3: 'x' is already declared (line 2)"),
    ("int f(int a) { int a; return a; }\nint main() { }", "'a' is already declared"),
    ("int main() { print(2147483648); }", "does not fit in 32 bits"),
    # semantic: arrays
    ("int main() { int x; x[0] = 1; }", "'x' is not an array"),
    ("int main() { int a[2]; a = 1; }", "array 'a' used without an index"),
    ("int main() { int a[2]; a[2] = 1; }", "index 2 is out of range"),
    # semantic: functions
    ("int main() {\n print(f(1));\n}", "line 2: function 'f' is not defined"),
    ("int f(int a) { return a; }\nint main() { print(f()); }", "takes 1 argument(s)"),
    ("int f() { return 1; }\nint f() { return 2; }\nint main() { }",
     "line 2: function 'f' is already defined (line 1)"),
    ("int f(int a, int b, int c, int d, int e) { return a; }\nint main() { }",
     "at most 4 are allowed"),
    ("int f() { int x; }\nint main() { }", "must return a value"),
    ("int f() { return 1; }\nint g() { return f(); }\nint main() { }",
     "only main may call functions"),
    # semantic: conditions
    ("int main() { int x; if (x) { print(x); } }", "must be a comparison"),
    ("int main() { int x = 1 < 2; }", "can only be used as a condition"),
])
def test_invalid_program_reports_an_error(monkeypatch, tmp_path, source, message):
    with pytest.raises(SystemExit) as error:
        run_compiler(monkeypatch, tmp_path, source)

    assert str(error.value.code).startswith("error: ")
    assert message in error.value.code
    assert not (tmp_path / "program.asm").exists()


def test_missing_source_file_reports_an_error(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "argv", ["compiler.py", "no_such_file.txt", "-o", "x.asm"])

    with pytest.raises(SystemExit, match="error: .*no_such_file.txt"):
        compiler.main()
