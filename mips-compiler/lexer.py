import re
from dataclasses import dataclass


@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int


KEYWORDS = {
    "int": "INT",
    "if": "IF",
    "else": "ELSE",
    "while": "WHILE",
    "for": "FOR",
    "return": "RETURN",
    "print": "PRINT",
}


TOKEN_SPEC = [
    ("WHITESPACE", r"[ \t\r\n]+"),
    ("COMMENT",    r"//[^\n]*"),

    # Two-character operators must come before shorter ones.
    ("LE",         r"<="),
    ("GE",         r">="),
    ("EQ",         r"=="),
    ("NE",         r"!="),

    ("NUMBER",     r"[0-9]+"),
    ("IDENTIFIER", r"[A-Za-z_][A-Za-z0-9_]*"),

    ("PLUS",       r"\+"),
    ("MINUS",      r"-"),
    ("STAR",       r"\*"),
    ("LT",         r"<"),
    ("GT",         r">"),
    ("ASSIGN",     r"="),

    ("LPAREN",     r"\("),
    ("RPAREN",     r"\)"),
    ("LBRACE",     r"\{"),
    ("RBRACE",     r"\}"),
    ("LBRACKET",   r"\["),
    ("RBRACKET",   r"\]"),
    ("SEMICOLON",  r";"),
    ("COMMA",      r","),
    ("QUESTION",   r"\?"),
    ("COLON",      r":"),
]


TOKEN_REGEX = re.compile(
    "|".join(
        f"(?P<{name}>{pattern})"
        for name, pattern in TOKEN_SPEC
    )
)


def tokenize(source):
    tokens = []
    line = 1
    column = 1
    position = 0

    while position < len(source):
        match = TOKEN_REGEX.match(source, position)

        if not match:
            char = source[position]
            raise SyntaxError(
                f"Unexpected character {char!r} "
                f"at line {line}, column {column}"
            )

        token_type = match.lastgroup
        value = match.group()
        token_line = line
        token_column = column

        # Track line and column before moving forward.
        line_breaks = value.count("\n")

        if line_breaks:
            line += line_breaks
            column = len(value) - value.rfind("\n")
        else:
            column += len(value)

        position = match.end()

        # Whitespace and comments are not parser tokens.
        if token_type in ("WHITESPACE", "COMMENT"):
            continue

        # Convert reserved words to their keyword token types.
        if token_type == "IDENTIFIER" and value in KEYWORDS:
            token_type = KEYWORDS[value]

        tokens.append(
            Token(token_type, value, token_line, token_column)
        )

    tokens.append(Token("EOF", "", line, column))
    return tokens

