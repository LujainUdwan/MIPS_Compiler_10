"""Shared by both code generation people and, later, the MIPS optimizations."""
from dataclasses import dataclass

@dataclass
class Instr:
    op: str
    args: tuple = ()
    def __str__(self):
        return f"    {self.op} {', '.join(self.args)}".rstrip()

@dataclass
class Label:
    name: str
    def __str__(self):
        return f"{self.name}:"

class Emitter:
    def __init__(self):
        self.code = []          # list of Instr and Label
        self._reg = 0
        self._label = 0
        self.scope = ""          # current function name, "" in main

    def emit(self, op, *args):
        self.code.append(Instr(op, tuple(str(a) for a in args)))

    def label(self, name):
        self.code.append(Label(name))

    def new_label(self):
        self._label += 1
        return f"L{self._label}"

    def new_reg(self):
        if self._reg > 9:
            raise RuntimeError("expression too complex: out of $t registers")
        reg = f"$t{self._reg}"
        self._reg += 1
        return reg

    def reset_regs(self):       # call at the start of each statement
        self._reg = 0

    def free_after(self, reg):  # registers above reg are no longer needed
        self._reg = int(reg[2:]) + 1

    def live_regs(self):        # registers currently holding values
        return [f"$t{i}" for i in range(self._reg)]

    def var(self, name):        # memory label for a variable
        if self.scope:
            return f"f{len(self.scope)}_{self.scope}_{name}"
        return f"v_{name}"      # prefix avoids clashes with names like b, j, add
