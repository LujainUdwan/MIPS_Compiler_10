from lexer import tokenize
from ast_nodes import (
    Program,
    FunctionDecl,
    MainFunction,
    Parameter,
    Block,
    VariableDecl,
    ArrayDecl,
    Assignment,
    ArrayAssignment,
    PrintStatement,
    ReturnStatement,
    IfStatement,
    WhileStatement,
    ForStatement,
    IntegerLiteral,
    Variable,
    ArrayAccess,
    FunctionCall,
    BinaryOp,
    TernaryOp,
)


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    # --------------------------------------------------------
    # Basic token operations
    # --------------------------------------------------------

    def current(self):
        return self.tokens[self.position]

    def advance(self):
        token = self.current()
        if token.type != "EOF":
            self.position += 1
        return token

    def match(self, *token_types):
        if self.current().type in token_types:
            return self.advance()
        return None

    def consume(self, token_type, message=None):
        token = self.current()

        if token.type != token_type:
            message = message or (
                f"Expected {token_type}, "
                f"got {token.type} ({token.value!r})"
            )
            raise SyntaxError(
                f"{message} at line {token.line}, "
                f"column {token.column}"
            )

        return self.advance()

    # --------------------------------------------------------
    # program = { function_decl }, main_function
    # --------------------------------------------------------

    def parse_program(self):
        functions = []

        while self.current().type == "INT":
            # main is an IDENTIFIER, not a keyword.
            if (
                self.position + 1 < len(self.tokens)
                and self.tokens[self.position + 1].type
                == "IDENTIFIER"
                and self.tokens[self.position + 1].value == "main"
            ):
                break

            functions.append(self.parse_function())

        main = self.parse_main()

        self.consume("EOF", "Unexpected content after main")

        return Program(functions=functions, main=main)

    def parse_function(self):
        line = self.consume("INT").line
        name = self.consume("IDENTIFIER").value

        self.consume("LPAREN")
        parameters = self.parse_parameters()
        self.consume("RPAREN")

        body = self.parse_block()

        return FunctionDecl(
            name=name,
            parameters=parameters,
            body=body,
            line=line,
        )

    def parse_main(self):
        self.consume("INT")
        name = self.consume("IDENTIFIER")

        if name.value != "main":
            raise SyntaxError(
                f"Expected main function at line {name.line}, "
                f"column {name.column}"
            )

        self.consume("LPAREN")
        self.consume("RPAREN")

        body = self.parse_block()

        return MainFunction(body=body)

    def parse_parameters(self):
        parameters = []

        if self.current().type == "RPAREN":
            return parameters

        while True:
            self.consume("INT", "Expected int in parameter")
            name = self.consume("IDENTIFIER")
            parameters.append(Parameter(name=name.value, line=name.line))

            if not self.match("COMMA"):
                break

        return parameters

    # --------------------------------------------------------
    # Blocks and statements
    # --------------------------------------------------------

    def parse_block(self):
        self.consume("LBRACE")
        statements = []

        while self.current().type not in ("RBRACE", "EOF"):
            statements.append(self.parse_statement())

        self.consume("RBRACE", "Expected '}' to close block")

        return Block(statements=statements)

    def parse_statement(self):
        token_type = self.current().type

        if token_type == "INT":
            return self.parse_declaration()

        if token_type == "IDENTIFIER":
            return self.parse_assignment_statement()

        if token_type == "IF":
            return self.parse_if()

        if token_type == "WHILE":
            return self.parse_while()

        if token_type == "FOR":
            return self.parse_for()

        if token_type == "PRINT":
            return self.parse_print()

        if token_type == "RETURN":
            return self.parse_return()

        if token_type == "LBRACE":
            return self.parse_block()

        token = self.current()
        raise SyntaxError(
            f"Unexpected token {token.value!r} "
            f"at line {token.line}, column {token.column}"
        )

    # --------------------------------------------------------
    # Declarations
    # --------------------------------------------------------

    def parse_declaration(self):
        line = self.consume("INT").line
        name = self.consume("IDENTIFIER").value

        # Array declaration: int numbers[10];
        if self.match("LBRACKET"):
            size_token = self.consume(
                "NUMBER",
                "Array size must be an integer literal",
            )
            size = int(size_token.value)

            if size <= 0:
                raise SyntaxError(
                    f"Array size must be positive at line "
                    f"{size_token.line}, column {size_token.column}"
                )

            self.consume("RBRACKET")
            self.consume("SEMICOLON")

            return ArrayDecl(name=name, size=size, line=line)

        # Variable declaration: int x; or int x = 5;
        initializer = None

        if self.match("ASSIGN"):
            initializer = self.parse_expression()

        self.consume("SEMICOLON")

        return VariableDecl(
            name=name,
            initializer=initializer,
            line=line,
        )

    # --------------------------------------------------------
    # Assignments
    # --------------------------------------------------------

    def parse_assignment_statement(self):
        name = self.consume("IDENTIFIER")
        assignment = self.parse_assignment_after_name(name)
        self.consume("SEMICOLON")
        return assignment

    def parse_assignment_after_name(self, name):
        # Array assignment: numbers[index] = value
        if self.match("LBRACKET"):
            index = self.parse_expression()
            self.consume("RBRACKET")
            self.consume("ASSIGN")
            expression = self.parse_expression()

            return ArrayAssignment(
                name=name.value,
                index=index,
                expression=expression,
                line=name.line,
            )

        # Scalar assignment: x = value
        self.consume("ASSIGN")

        expression = self.parse_expression()

        return Assignment(
            name=name.value,
            expression=expression,
            line=name.line,
        )

    # --------------------------------------------------------
    # print and return
    # --------------------------------------------------------

    def parse_print(self):
        self.consume("PRINT")
        self.consume("LPAREN")
        expression = self.parse_expression()
        self.consume("RPAREN")
        self.consume("SEMICOLON")

        return PrintStatement(expression=expression)

    def parse_return(self):
        line = self.consume("RETURN").line
        expression = self.parse_expression()
        self.consume("SEMICOLON")

        return ReturnStatement(expression=expression, line=line)

    # --------------------------------------------------------
    # Conditions and control flow
    # --------------------------------------------------------

    def parse_if(self):
        line = self.consume("IF").line
        self.consume("LPAREN")
        condition = self.parse_comparison()
        self.consume("RPAREN")

        then_block = self.parse_block()
        else_block = None

        if self.match("ELSE"):
            else_block = self.parse_block()

        return IfStatement(
            condition=condition,
            then_block=then_block,
            else_block=else_block,
            line=line,
        )

    def parse_while(self):
        line = self.consume("WHILE").line
        self.consume("LPAREN")
        condition = self.parse_comparison()
        self.consume("RPAREN")

        body = self.parse_block()

        return WhileStatement(
            condition=condition,
            body=body,
            line=line,
        )

    def parse_for(self):
        line = self.consume("FOR").line
        self.consume("LPAREN")

        # for_init = identifier "=" expression
        init_name = self.consume("IDENTIFIER")
        init = self.parse_assignment_after_name(init_name)
        self.consume("SEMICOLON")

        condition = self.parse_comparison()
        self.consume("SEMICOLON")

        # for_update = identifier "=" expression
        update_name = self.consume("IDENTIFIER")
        update = self.parse_assignment_after_name(update_name)

        self.consume("RPAREN")
        body = self.parse_block()

        # The grammar requires scalar assignments for init/update.
        if not isinstance(init, Assignment):
            raise SyntaxError(
                f"Array assignment is not allowed in for initialization "
                f"at line {init.line}"
            )

        if not isinstance(update, Assignment):
            raise SyntaxError(
                f"Array assignment is not allowed in for update "
                f"at line {update.line}"
            )

        return ForStatement(
            init=init,
            condition=condition,
            update=update,
            body=body,
            line=line,
        )

    # --------------------------------------------------------
    # Expressions
    #
    # expression -> ternary_expression
    # ternary    -> comparison [ ? expression : expression ]
    # comparison -> additive [ comparison_operator additive ]
    # additive   -> multiplicative { (+ | -) multiplicative }
    # multiplicative -> primary { * primary }
    # --------------------------------------------------------

    def parse_expression(self):
        condition = self.parse_comparison()

        if self.match("QUESTION"):
            true_expression = self.parse_expression()
            self.consume("COLON")
            false_expression = self.parse_expression()

            return TernaryOp(
                condition=condition,
                true_expression=true_expression,
                false_expression=false_expression,
                line=condition.line,
            )

        return condition

    def parse_comparison(self):
        expression = self.parse_additive()

        operators = {
            "LT": "<",
            "GT": ">",
            "LE": "<=",
            "GE": ">=",
            "EQ": "==",
            "NE": "!=",
        }

        token_type = self.current().type

        if token_type in operators:
            operator = operators[token_type]
            line = self.advance().line
            right = self.parse_additive()

            expression = BinaryOp(
                left=expression,
                operator=operator,
                right=right,
                line=line,
            )

            # The grammar permits at most one comparison operator.
            if self.current().type in operators:
                token = self.current()
                raise SyntaxError(
                    f"Chained comparisons are not supported at "
                    f"line {token.line}, column {token.column}"
                )

        return expression

    def parse_additive(self):
        expression = self.parse_multiplicative()

        while self.current().type in ("PLUS", "MINUS"):
            operator_token = self.advance()
            right = self.parse_multiplicative()

            expression = BinaryOp(
                left=expression,
                operator=operator_token.value,
                right=right,
                line=operator_token.line,
            )

        return expression

    def parse_multiplicative(self):
        expression = self.parse_primary()

        while self.current().type == "STAR":
            operator_token = self.advance()
            right = self.parse_primary()

            expression = BinaryOp(
                left=expression,
                operator=operator_token.value,
                right=right,
                line=operator_token.line,
            )

        return expression

    # --------------------------------------------------------
    # Primary expressions
    # --------------------------------------------------------

    def parse_primary(self):
        token = self.current()

        if self.match("NUMBER"):
            return IntegerLiteral(value=int(token.value), line=token.line)

        if self.match("LPAREN"):
            expression = self.parse_expression()
            self.consume("RPAREN")
            return expression

        if self.current().type == "IDENTIFIER":
            name = self.advance().value

            # Function call: multiply(a, b)
            if self.match("LPAREN"):
                arguments = []

                if self.current().type != "RPAREN":
                    arguments.append(self.parse_expression())

                    while self.match("COMMA"):
                        arguments.append(self.parse_expression())

                self.consume("RPAREN")

                return FunctionCall(
                    name=name,
                    arguments=arguments,
                    line=token.line,
                )

            # Array access: numbers[index]
            if self.match("LBRACKET"):
                index = self.parse_expression()
                self.consume("RBRACKET")

                return ArrayAccess(
                    name=name,
                    index=index,
                    line=token.line,
                )

            # Ordinary variable: x
            return Variable(name=name, line=token.line)

        raise SyntaxError(
            f"Expected an expression, got {token.value!r} "
            f"at line {token.line}, column {token.column}"
        )


# ------------------------------------------------------------
# Public entry points
# ------------------------------------------------------------

def parse(tokens):
    """Parse a list of tokens and return a Program AST."""
    return Parser(tokens).parse_program()


def parse_source(source):
    """Tokenize source code and parse it into an AST."""
    return parse(tokenize(source))