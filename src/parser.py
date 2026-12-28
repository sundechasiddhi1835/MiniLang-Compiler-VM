
"""
MiniLang Parser
Mini Compiler and Virtual Machine
Version 1.0
"""

from src.ast_nodes import (
    Program, VariableDeclaration, Assignment,
    PrintStatement, IfStatement, WhileStatement,
    BinaryExpression, UnaryExpression,
    NumberLiteral, StringLiteral,
    BooleanLiteral, Variable
)


class ParseError(Exception):
    pass


class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def current_token(self):
        if self.position >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[self.position]

    def advance(self):
        token = self.current_token()
        if token.type != "EOF":
            self.position += 1
        return token

    def check(self, token_type, value=None):
        token = self.current_token()

        if token.type != token_type:
            return False

        if value is not None and token.value != value:
            return False

        return True

    def error(self, message):
        token = self.current_token()
        raise ParseError(
            f"{message} at line {token.line}, "
            f"column {token.column}. Found: {token.value!r}"
        )

    def expect(self, token_type, value=None):
        if not self.check(token_type, value):
            self.error(f"Expected {value or token_type}")
        return self.advance()

    def parse(self):
        statements = []

        while not self.check("EOF"):
            statements.append(self.parse_statement())

        return Program(statements)

    def parse_statement(self):

        if self.check("KEYWORD", "LET"):
            return self.parse_declaration()

        if self.check("KEYWORD", "PRINT"):
            return self.parse_print()

        if self.check("KEYWORD", "IF"):
            return self.parse_if()

        if self.check("KEYWORD", "WHILE"):
            return self.parse_while()

        if self.check("IDENTIFIER"):
            return self.parse_assignment()

        self.error("Unexpected token in statement")

    def parse_declaration(self):
        self.expect("KEYWORD", "LET")
        name = self.expect("IDENTIFIER").value
        self.expect("ASSIGN")
        value = self.parse_expression()
        self.expect("SEMICOLON")
        return VariableDeclaration(name, value)

    def parse_assignment(self):
        name = self.expect("IDENTIFIER").value
        self.expect("ASSIGN")
        value = self.parse_expression()
        self.expect("SEMICOLON")
        return Assignment(name, value)

    def parse_print(self):
        self.expect("KEYWORD", "PRINT")
        expression = self.parse_expression()
        self.expect("SEMICOLON")
        return PrintStatement(expression)

    def parse_if(self):
        self.expect("KEYWORD", "IF")
        condition = self.parse_expression()
        then_branch = self.parse_block()
        else_branch = None

        if self.check("KEYWORD", "ELSE"):
            self.advance()
            else_branch = self.parse_block()

        return IfStatement(condition, then_branch, else_branch)

    def parse_while(self):
        self.expect("KEYWORD", "WHILE")
        condition = self.parse_expression()
        body = self.parse_block()
        return WhileStatement(condition, body)

    def parse_block(self):
        self.expect("LEFT_BRACE")
        statements = []

        while not self.check("RIGHT_BRACE") and not self.check("EOF"):
            statements.append(self.parse_statement())

        self.expect("RIGHT_BRACE")
        return statements

    def parse_expression(self):
        return self.parse_or()

    def parse_or(self):
        expression = self.parse_and()

        while self.check("KEYWORD", "OR"):
            operator = self.advance().value
            right = self.parse_and()
            expression = BinaryExpression(expression, operator, right)

        return expression

    def parse_and(self):
        expression = self.parse_equality()

        while self.check("KEYWORD", "AND"):
            operator = self.advance().value
            right = self.parse_equality()
            expression = BinaryExpression(expression, operator, right)

        return expression

    def parse_equality(self):
        expression = self.parse_comparison()

        while self.check("EQUAL") or self.check("NOT_EQUAL"):
            operator = self.advance().value
            right = self.parse_comparison()
            expression = BinaryExpression(expression, operator, right)

        return expression

    def parse_comparison(self):
        expression = self.parse_term()

        while (
            self.check("GREATER")
            or self.check("LESS")
            or self.check("GREATER_EQUAL")
            or self.check("LESS_EQUAL")
        ):
            operator = self.advance().value
            right = self.parse_term()
            expression = BinaryExpression(expression, operator, right)

        return expression

    def parse_term(self):
        expression = self.parse_factor()

        while self.check("PLUS") or self.check("MINUS"):
            operator = self.advance().value
            right = self.parse_factor()
            expression = BinaryExpression(expression, operator, right)

        return expression

    def parse_factor(self):
        expression = self.parse_unary()

        while (
            self.check("MULTIPLY")
            or self.check("DIVIDE")
            or self.check("MODULO")
        ):
            operator = self.advance().value
            right = self.parse_unary()
            expression = BinaryExpression(expression, operator, right)

        return expression

    def parse_unary(self):

        if self.check("MINUS") or self.check("KEYWORD", "NOT"):
            operator = self.advance().value
            operand = self.parse_unary()
            return UnaryExpression(operator, operand)

        return self.parse_primary()

    def parse_primary(self):

        if self.check("INTEGER") or self.check("FLOAT"):
            return NumberLiteral(self.advance().value)

        if self.check("STRING"):
            return StringLiteral(self.advance().value)

        if self.check("KEYWORD", "TRUE"):
            self.advance()
            return BooleanLiteral(True)

        if self.check("KEYWORD", "FALSE"):
            self.advance()
            return BooleanLiteral(False)

        if self.check("IDENTIFIER"):
            return Variable(self.advance().value)

        if self.check("LEFT_PAREN"):
            self.advance()
            expression = self.parse_expression()
            self.expect("RIGHT_PAREN")
            return expression

        self.error("Expected an expression")


# Convenience function

def parse(tokens):
    parser = Parser(tokens)
    return parser.parse()
