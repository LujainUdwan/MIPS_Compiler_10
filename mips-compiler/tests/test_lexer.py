import pytest
from lexer import tokenize


def test_keywords_and_identifiers():
    tokens = tokenize("int score;")

    assert [(t.type, t.value) for t in tokens] == [
        ("INT", "int"),
        ("IDENTIFIER", "score"),
        ("SEMICOLON", ";"),
        ("EOF", ""),
    ]


def test_integer_and_arithmetic_operators():
    tokens = tokenize("x = 5 + 3 - 2 * 4;")

    assert [t.type for t in tokens] == [
        "IDENTIFIER",
        "ASSIGN",
        "NUMBER",
        "PLUS",
        "NUMBER",
        "MINUS",
        "NUMBER",
        "STAR",
        "NUMBER",
        "SEMICOLON",
        "EOF",
    ]


def test_two_character_comparison_operators():
    tokens = tokenize("a <= b >= c == d != e")

    assert [t.type for t in tokens] == [
        "IDENTIFIER",
        "LE",
        "IDENTIFIER",
        "GE",
        "IDENTIFIER",
        "EQ",
        "IDENTIFIER",
        "NE",
        "IDENTIFIER",
        "EOF",
    ]


def test_single_character_comparison_operators():
    tokens = tokenize("a < b > c")

    assert [t.type for t in tokens] == [
        "IDENTIFIER",
        "LT",
        "IDENTIFIER",
        "GT",
        "IDENTIFIER",
        "EOF",
    ]


def test_whitespace_and_comments_are_skipped():
    tokens = tokenize("int x; // comment\nprint(x);")

    assert [t.type for t in tokens] == [
        "INT",
        "IDENTIFIER",
        "SEMICOLON",
        "PRINT",
        "LPAREN",
        "IDENTIFIER",
        "RPAREN",
        "SEMICOLON",
        "EOF",
    ]


def test_line_and_column_tracking():
    tokens = tokenize("int x;\nprint(x);")

    x_token = tokens[1]
    print_token = tokens[3]

    assert (x_token.line, x_token.column) == (1, 5)
    assert (print_token.line, print_token.column) == (2, 1)


def test_unexpected_character_reports_location():
    with pytest.raises(
        SyntaxError, match="line 1, column 7"
    ):
        tokenize("int x @;")


def test_eof_is_added_for_empty_input():
    tokens = tokenize("")

    assert len(tokens) == 1
    assert tokens[0].type == "EOF"
    assert tokens[0].value == ""


def test_array_and_ternary_symbols():
    tokens = tokenize("arr[2] = x ? y : z;")

    assert [t.type for t in tokens] == [
        "IDENTIFIER",
        "LBRACKET",
        "NUMBER",
        "RBRACKET",
        "ASSIGN",
        "IDENTIFIER",
        "QUESTION",
        "IDENTIFIER",
        "COLON",
        "IDENTIFIER",
        "SEMICOLON",
        "EOF",
    ]