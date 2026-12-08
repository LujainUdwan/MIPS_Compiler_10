"""What the lexer hands to the parser: a list of Token, ending with EOF."""
from dataclasses import dataclass

KEYWORDS = {"int", "if", "else", "while", "for", "print", "return"}

@dataclass
class Token:
    kind: str    # 'NUMBER', 'NAME', 'KEYWORD', 'SYMBOL' or 'EOF'
    text: str    # exactly as written, e.g. '12', 'x', 'while', '<='
    line: int
