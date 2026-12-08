"""The AST: what the parser builds and every later stage reads. Python 3.10+."""
from dataclasses import dataclass

# ---------- expressions ----------
@dataclass
class Num:
    value: int
    line: int = 0

@dataclass
class Var:
    name: str
    line: int = 0

@dataclass
class ArrayRef:            # a[i]
    name: str
    index: object
    line: int = 0

@dataclass
class BinOp:               # op is '+', '-' or '*'
    op: str
    left: object
    right: object
    line: int = 0

@dataclass
class Call:                # f(x, y)
    name: str
    args: list
    line: int = 0

@dataclass
class Compare:             # op is < > <= >= == !=
    op: str
    left: object
    right: object
    line: int = 0

@dataclass
class Ternary:             # (cond) ? if_true : if_false
    cond: Compare
    if_true: object
    if_false: object
    line: int = 0

# ---------- statements ----------
@dataclass
class VarDecl:             # int x;  or  int x = 3;
    name: str
    init: object           # expression, Ternary, or None
    line: int = 0

@dataclass
class ArrayDecl:           # int a[5];
    name: str
    size: int
    line: int = 0

@dataclass
class Assign:
    target: object         # Var or ArrayRef
    value: object          # expression or Ternary
    line: int = 0

@dataclass
class If:
    cond: Compare
    then_body: list
    else_body: list        # [] when there is no else
    line: int = 0

@dataclass
class While:
    cond: Compare
    body: list
    line: int = 0

@dataclass
class For:
    init: Assign
    cond: Compare
    step: Assign
    body: list
    line: int = 0

@dataclass
class Print:
    value: object
    line: int = 0

@dataclass
class Return:
    value: object
    line: int = 0

# ---------- top level ----------
@dataclass
class Function:
    name: str
    params: list           # list of names (str)
    body: list
    line: int = 0

@dataclass
class Program:
    functions: list
    body: list             # top-level statements = main
