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

    def at(self, node, token):
        """Record the token's line on the node, for error messages."""
        node.line = token.line
        return node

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
        self.consume("INT")
        name_token = self.consume("IDENTIFIER")
        name = name_token.value

        self.consume("LPAREN")
        parameters = self.parse_parameters()
        self.consume("RPAREN")

        body = self.parse_block()

        return self.at(FunctionDecl(
            name=name,
            parameters=parameters,
            body=body,
        ), name_token)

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

        return self.at(MainFunction(body=body), name)

    def parse_parameters(self):
        parameters = []

        if self.current().type == "RPAREN":
            return parameters

        while True:
            self.consume("INT", "Expected int in parameter")
            name_token = self.consume("IDENTIFIER")
            parameters.append(
                self.at(Parameter(name=name_token.value), name_token)
            )

            if not self.match("COMMA"):
                break

        return parameters

    # --------------------------------------------------------
    # Blocks and statements
    # --------------------------------------------------------

    def parse_block(self):
        brace = self.consume("LBRACE")
        statements = []

        while self.current().type not in ("RBRACE", "EOF"):
            statements.append(self.parse_statement())

        self.consume("RBRACE", "Expected '}' to close block")

        return self.at(Block(statements=statements), brace)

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
        self.consume("INT")
        name_token = self.consume("IDENTIFIER")
        name = name_token.value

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

            return self.at(ArrayDecl(name=name, size=size), name_token)

        # Variable declaration: int x; or int x = 5;
        initializer = None

        if self.match("ASSIGN"):
            initializer = self.parse_expression()

        self.consume("SEMICOLON")

        return self.at(VariableDecl(
            name=name,
            initializer=initializer,
        ), name_token)

    # --------------------------------------------------------
    # Assignments
    # --------------------------------------------------------

    def parse_assignment_statement(self):
        name_token = self.consume("IDENTIFIER")
        assignment = self.parse_assignment_after_name(name_token)
        self.consume("SEMICOLON")
        return assignment

    def parse_assignment_after_name(self, name_token):
        name = name_token.value

        # Array assignment: numbers[index] = value
        if self.match("LBRACKET"):
            index = self.parse_expression()
            self.consume("RBRACKET")
            self.consume("ASSIGN")
            expression = self.parse_expression()

            return self.at(ArrayAssignment(
                name=name,
                index=index,
                expression=expression,
            ), name_token)

        # Scalar assignment: x = value
        self.consume("ASSIGN")

        expression = self.parse_expression()

        return self.at(Assignment(
            name=name,
            expression=expression,
        ), name_token)

    # --------------------------------------------------------
    # print and return
    # --------------------------------------------------------

    def parse_print(self):
        keyword = self.consume("PRINT")
        self.consume("LPAREN")
        expression = self.parse_expression()
        self.consume("RPAREN")
        self.consume("SEMICOLON")

        return self.at(PrintStatement(expression=expression), keyword)

    def parse_return(self):
        keyword = self.consume("RETURN")
        expression = self.parse_expression()
        self.consume("SEMICOLON")

        return self.at(ReturnStatement(expression=expression), keyword)

    # --------------------------------------------------------
    # Conditions and control flow
    # --------------------------------------------------------

    def parse_if(self):
        keyword = self.consume("IF")
        self.consume("LPAREN")
        condition = self.parse_comparison()
        self.consume("RPAREN")

        then_block = self.parse_block()
        else_block = None

        if self.match("ELSE"):
            else_block = self.parse_block()

        return self.at(IfStatement(
            condition=condition,
            then_block=then_block,
            else_block=else_block,
        ), keyword)

    def parse_while(self):
        keyword = self.consume("WHILE")
        self.consume("LPAREN")
        condition = self.parse_comparison()
        self.consume("RPAREN")

        body = self.parse_block()

        return self.at(WhileStatement(
            condition=condition,
            body=body,
        ), keyword)

    def parse_for(self):
        keyword = self.consume("FOR")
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
                "Array assignment is not allowed in for initialization"
            )

        if not isinstance(update, Assignment):
            raise SyntaxError(
                "Array assignment is not allowed in for update"
            )

        return self.at(ForStatement(
            init=init,
            condition=condition,
            update=update,
            body=body,
        ), keyword)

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
        start = self.current()
        condition = self.parse_comparison()

        if self.match("QUESTION"):
            true_expression = self.parse_expression()
            self.consume("COLON")
            false_expression = self.parse_expression()

            return self.at(TernaryOp(
                condition=condition,
                true_expression=true_expression,
                false_expression=false_expression,
            ), start)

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
            operator_token = self.advance()
            right = self.parse_additive()

            expression = self.at(BinaryOp(
                left=expression,
                operator=operator,
                right=right,
            ), operator_token)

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

            expression = self.at(BinaryOp(
                left=expression,
                operator=operator_token.value,
                right=right,
            ), operator_token)

        return expression

    def parse_multiplicative(self):
        expression = self.parse_primary()

        while self.current().type == "STAR":
            operator_token = self.advance()
            right = self.parse_primary()

            expression = self.at(BinaryOp(
                left=expression,
                operator=operator_token.value,
                right=right,
            ), operator_token)

        return expression

    # --------------------------------------------------------
    # Primary expressions
    # --------------------------------------------------------

    def parse_primary(self):
        token = self.current()

        if self.match("NUMBER"):
            return self.at(IntegerLiteral(value=int(token.value)), token)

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

                return self.at(FunctionCall(
                    name=name,
                    arguments=arguments,
                ), token)

            # Array access: numbers[index]
            if self.match("LBRACKET"):
                index = self.parse_expression()
                self.consume("RBRACKET")

                return self.at(ArrayAccess(
                    name=name,
                    index=index,
                ), token)

            # Ordinary variable: x
            return self.at(Variable(name=name), token)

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