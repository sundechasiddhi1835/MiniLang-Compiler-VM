
"""
MiniLang Three-Address Code Generator
Version: 1.0

Converts MiniLang Abstract Syntax Trees into TAC.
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

from src.intermediate_code import Instruction, IntermediateProgram


class CodeGenerationError(Exception):
    """Raised when intermediate code generation fails."""
    pass


class CodeGenerator:
    """Generates Three-Address Code from an AST."""

    def __init__(self):
        self.program = IntermediateProgram()
        self.temp_count = 0
        self.label_count = 0

    def new_temp(self):
        """Generate a unique temporary variable."""
        self.temp_count += 1
        return "t{}".format(self.temp_count)

    def new_label(self):
        """Generate a unique control-flow label."""
        self.label_count += 1
        return "L{}".format(self.label_count)

    def generate(self, ast):
        """Generate intermediate code for a complete AST."""
        if not isinstance(ast, Program):
            raise CodeGenerationError("Expected a Program AST node.")

        self.program = IntermediateProgram()
        self.temp_count = 0
        self.label_count = 0

        for statement in ast.statements:
            self._generate_statement(statement)

        return self.program

    def _emit(self, operation, result=None, arg1=None, arg2=None):
        instruction = Instruction(operation, result, arg1, arg2)
        self.program.add(instruction)
        return instruction

    def _generate_statement(self, statement):

        if isinstance(statement, VariableDeclaration):
            value = self._generate_expression(statement.value)
            self._emit("ASSIGN", statement.name, value)

        elif isinstance(statement, Assignment):
            value = self._generate_expression(statement.value)
            self._emit("ASSIGN", statement.name, value)

        elif isinstance(statement, PrintStatement):
            value = self._generate_expression(statement.expression)
            self._emit("PRINT", arg1=value)

        elif isinstance(statement, IfStatement):
            self._generate_if(statement)

        elif isinstance(statement, WhileStatement):
            self._generate_while(statement)

        else:
            raise CodeGenerationError(
                "Unsupported statement: {}".format(
                    type(statement).__name__
                )
            )

    def _generate_if(self, statement):
        """Generate conditional and optional ELSE code."""

        condition = self._generate_expression(statement.condition)
        else_label = self.new_label()
        end_label = self.new_label()

        self._emit("IF_FALSE", else_label, condition)

        for child in statement.then_branch:
            self._generate_statement(child)

        if statement.else_branch is not None:
            self._emit("GOTO", end_label)
            self._emit("LABEL", else_label)

            for child in statement.else_branch:
                self._generate_statement(child)

            self._emit("LABEL", end_label)
        else:
            self._emit("LABEL", else_label)

    def _generate_while(self, statement):
        """Generate loop start, condition and exit labels."""

        start_label = self.new_label()
        end_label = self.new_label()

        self._emit("LABEL", start_label)

        condition = self._generate_expression(statement.condition)
        self._emit("IF_FALSE", end_label, condition)

        for child in statement.body:
            self._generate_statement(child)

        self._emit("GOTO", start_label)
        self._emit("LABEL", end_label)

    def _generate_expression(self, expression):

        if isinstance(expression, NumberLiteral):
            return str(expression.value)

        if isinstance(expression, StringLiteral):
            return repr(expression.value)

        if isinstance(expression, BooleanLiteral):
            return "TRUE" if expression.value else "FALSE"

        if isinstance(expression, Variable):
            return expression.name

        if isinstance(expression, UnaryExpression):
            operand = self._generate_expression(expression.operand)
            result = self.new_temp()

            self._emit(
                "UNARY",
                result,
                operand,
                str(expression.operator).upper()
            )

            return result

        if isinstance(expression, BinaryExpression):
            left = self._generate_expression(expression.left)
            right = self._generate_expression(expression.right)

            result = self.new_temp()

            self._emit(
                "BINARY",
                result,
                left,
                (str(expression.operator).upper(), right)
            )

            return result

        raise CodeGenerationError(
            "Unsupported expression: {}".format(
                type(expression).__name__
            )
        )


def generate_intermediate_code(ast):
    """Convenience function for generating TAC."""
    generator = CodeGenerator()
    return generator.generate(ast)
