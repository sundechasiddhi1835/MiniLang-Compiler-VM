
"""
MiniLang Semantic Analyzer
Version: 1.0

Checks variable declarations, scopes, expressions,
assignments, and data type compatibility.
"""

from src.ast_nodes import (
    Program,
    VariableDeclaration,
    Assignment,
    PrintStatement,
    IfStatement,
    WhileStatement,
    BinaryExpression,
    UnaryExpression,
    NumberLiteral,
    StringLiteral,
    BooleanLiteral,
    Variable
)

from src.symbol_table import SymbolTable, SymbolTableError


class SemanticError(Exception):
    """Raised when a semantic error is detected."""
    pass


class SemanticAnalyzer:
    """Analyzes the semantic correctness of a MiniLang program."""

    def __init__(self):
        self.symbol_table = SymbolTable()

    def analyze(self, program):
        """Analyze a complete AST program."""
        if not isinstance(program, Program):
            raise SemanticError("Expected a Program AST node.")

        for statement in program.statements:
            self._analyze_statement(statement)

        return True

    def _analyze_statement(self, statement):

        if isinstance(statement, VariableDeclaration):
            self._analyze_declaration(statement)

        elif isinstance(statement, Assignment):
            self._analyze_assignment(statement)

        elif isinstance(statement, PrintStatement):
            self._analyze_expression(statement.expression)

        elif isinstance(statement, IfStatement):
            self._analyze_if(statement)

        elif isinstance(statement, WhileStatement):
            self._analyze_while(statement)

        else:
            raise SemanticError(
                "Unsupported statement: {}".format(
                    type(statement).__name__
                )
            )

    def _analyze_declaration(self, statement):
        """Check and register a variable declaration."""

        data_type = self._analyze_expression(statement.value)

        try:
            self.symbol_table.define(statement.name, data_type)
        except SymbolTableError as error:
            raise SemanticError(str(error))

    def _analyze_assignment(self, statement):
        """Check assignment and variable declaration."""

        data_type = self._analyze_expression(statement.value)

        try:
            self.symbol_table.assign(statement.name, data_type)
        except SymbolTableError as error:
            raise SemanticError(str(error))

    def _analyze_if(self, statement):
        """Analyze IF and ELSE branches."""

        condition_type = self._analyze_expression(
            statement.condition
        )

        if condition_type != "bool":
            raise SemanticError(
                "IF condition must be boolean, not {}.".format(
                    condition_type
                )
            )

        self.symbol_table.enter_scope()

        try:
            for child in statement.then_branch:
                self._analyze_statement(child)
        finally:
            self.symbol_table.exit_scope()

        if statement.else_branch is not None:
            self.symbol_table.enter_scope()

            try:
                for child in statement.else_branch:
                    self._analyze_statement(child)
            finally:
                self.symbol_table.exit_scope()

    def _analyze_while(self, statement):
        """Analyze WHILE loop condition and body."""

        condition_type = self._analyze_expression(
            statement.condition
        )

        if condition_type != "bool":
            raise SemanticError(
                "WHILE condition must be boolean, not {}.".format(
                    condition_type
                )
            )

        self.symbol_table.enter_scope()

        try:
            for child in statement.body:
                self._analyze_statement(child)
        finally:
            self.symbol_table.exit_scope()

    def _analyze_expression(self, expression):
        """Determine the data type of an expression."""

        if isinstance(expression, NumberLiteral):
            if isinstance(expression.value, bool):
                raise SemanticError(
                    "Boolean value cannot be treated as a number."
                )

            if isinstance(expression.value, int):
                return "int"

            if isinstance(expression.value, float):
                return "float"

            raise SemanticError("Invalid numeric literal.")

        if isinstance(expression, StringLiteral):
            return "string"

        if isinstance(expression, BooleanLiteral):
            return "bool"

        if isinstance(expression, Variable):
            symbol = self.symbol_table.resolve(expression.name)

            if symbol is None:
                raise SemanticError(
                    "Variable '{}' has not been declared.".format(
                        expression.name
                    )
                )

            return symbol.data_type

        if isinstance(expression, UnaryExpression):
            return self._analyze_unary(expression)

        if isinstance(expression, BinaryExpression):
            return self._analyze_binary(expression)

        raise SemanticError(
            "Unsupported expression: {}".format(
                type(expression).__name__
            )
        )

    def _analyze_unary(self, expression):
        """Check unary operators."""

        operator = str(expression.operator).upper()
        operand_type = self._analyze_expression(expression.operand)

        if operator == "NOT":
            if operand_type != "bool":
                raise SemanticError(
                    "NOT operator requires a boolean operand."
                )
            return "bool"

        if operator == "-":
            if operand_type not in ("int", "float"):
                raise SemanticError(
                    "Unary minus requires a numeric operand."
                )
            return operand_type

        raise SemanticError(
            "Unsupported unary operator: {}".format(operator)
        )

    def _analyze_binary(self, expression):
        """Check binary operators and their operand types."""

        operator = str(expression.operator).upper()

        left_type = self._analyze_expression(expression.left)
        right_type = self._analyze_expression(expression.right)

        numeric_types = ("int", "float")

        if operator in ("+", "-", "*", "/", "%"):

            if operator == "+" and (
                left_type == "string" and right_type == "string"
            ):
                return "string"

            if (
                left_type not in numeric_types
                or right_type not in numeric_types
            ):
                raise SemanticError(
                    "Arithmetic operator '{}' requires numeric operands.".format(
                        operator
                    )
                )

            if operator == "/":
                return "float"

            if "float" in (left_type, right_type):
                return "float"

            return "int"

        if operator in (">", "<", ">=", "<="):
            if (
                left_type not in numeric_types
                or right_type not in numeric_types
            ):
                raise SemanticError(
                    "Comparison operator '{}' requires numeric operands.".format(
                        operator
                    )
                )
            return "bool"

        if operator in ("==", "!="):
            compatible = (
                left_type == right_type
                or (
                    left_type in numeric_types
                    and right_type in numeric_types
                )
            )

            if not compatible:
                raise SemanticError(
                    "Equality operands must have compatible types."
                )

            return "bool"

        if operator in ("AND", "OR"):
            if left_type != "bool" or right_type != "bool":
                raise SemanticError(
                    "Logical operator '{}' requires boolean operands.".format(
                        operator
                    )
                )
            return "bool"

        raise SemanticError(
            "Unsupported binary operator: {}".format(operator)
        )


def analyze(program):
    """Convenience function for semantic analysis."""
    analyzer = SemanticAnalyzer()
    return analyzer.analyze(program)
