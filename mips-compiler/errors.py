class CompileError(Exception):
    def __init__(self, line, message):
        super().__init__(f"line {line}: {message}")
