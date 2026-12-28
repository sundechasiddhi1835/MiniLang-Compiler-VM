
"""
MiniLang Semantic Analyzer Test Suite
Version: 1.0

Tests declarations, assignments, data types,
expressions, scopes, and parser integration.
"""

import unittest

from src.lexer import tokenize
from src.parser import parse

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

from src.semantic_analyzer import SemanticAnalyzer, SemanticError
from src.symbol_table import SymbolTable, SymbolTableError


def analyze_source(source):
    """Compile source through lexer, parser, and semantic analyzer."""
    tokens = tokenize(source)
    program = parse(tokens)

    analyzer = SemanticAnalyzer()
    return analyzer.analyze(program)


class TestSymbolTable(unittest.TestCase):

    def test_variable_declaration(self):
        table = SymbolTable()
        table.define("age", "int")
        self.assertEqual(table.resolve("age").data_type, "int")

    def test_duplicate_declaration(self):
        table = SymbolTable()
        table.define("age", "int")

        with self.assertRaises(SymbolTableError):
            table.define("age", "int")

    def test_nested_scope(self):
        table = SymbolTable()
        table.define("x", "int")
        table.enter_scope()
        table.define("y", "string")

        self.assertIsNotNone(table.resolve("x"))
        self.assertIsNotNone(table.resolve("y"))

        table.exit_scope()

        self.assertIsNotNone(table.resolve("x"))
        self.assertIsNone(table.resolve("y"))


class TestSemanticAnalyzer(unittest.TestCase):

    def test_valid_declaration_and_print(self):
        self.assertTrue(
            analyze_source("LET age = 21; PRINT age;")
        )

    def test_valid_assignment(self):
        self.assertTrue(
            analyze_source(
                "LET score = 10; score = 20; PRINT score;"
            )
        )

    def test_valid_numeric_expression(self):
        self.assertTrue(
            analyze_source(
                "LET result = (10 + 5) * 2; PRINT result;"
            )
        )

    def test_valid_float_assignment(self):
        self.assertTrue(
            analyze_source(
                "LET price = 10.5; price = 20; PRINT price;"
            )
        )

    def test_undeclared_variable(self):
        with self.assertRaises(SemanticError):
            analyze_source("PRINT unknown;")

    def test_duplicate_variable(self):
        with self.assertRaises(SemanticError):
            analyze_source(
                "LET age = 20; LET age = 25;"
            )

    def test_assignment_to_undeclared_variable(self):
        with self.assertRaises(SemanticError):
            analyze_source("score = 50;")

    def test_incompatible_assignment(self):
        with self.assertRaises(SemanticError):
            analyze_source(
                'LET age = 20; age = "twenty";'
            )

    def test_invalid_arithmetic_types(self):
        program = Program([
            PrintStatement(
                BinaryExpression(
                    StringLiteral("hello"),
                    "-",
                    NumberLiteral(5)
                )
            )
        ])

        with self.assertRaises(SemanticError):
            SemanticAnalyzer().analyze(program)

    def test_invalid_logical_types(self):
        program = Program([
            PrintStatement(
                BinaryExpression(
                    NumberLiteral(10),
                    "AND",
                    BooleanLiteral(True)
                )
            )
        ])

        with self.assertRaises(SemanticError):
            SemanticAnalyzer().analyze(program)

    def test_invalid_if_condition(self):
        program = Program([
            IfStatement(
                NumberLiteral(10),
                []
            )
        ])

        with self.assertRaises(SemanticError):
            SemanticAnalyzer().analyze(program)

    def test_valid_if_condition(self):
        program = Program([
            IfStatement(
                BooleanLiteral(True),
                [VariableDeclaration("inside", NumberLiteral(10))]
            )
        ])

        self.assertTrue(SemanticAnalyzer().analyze(program))

    def test_block_scope(self):
        program = Program([
            IfStatement(
                BooleanLiteral(True),
                [VariableDeclaration("inside", NumberLiteral(10))]
            ),
            PrintStatement(Variable("inside"))
        ])

        with self.assertRaises(SemanticError):
            SemanticAnalyzer().analyze(program)

    def test_valid_while_condition(self):
        program = Program([
            WhileStatement(
                BooleanLiteral(False),
                []
            )
        ])

        self.assertTrue(SemanticAnalyzer().analyze(program))

    def test_invalid_while_condition(self):
        program = Program([
            WhileStatement(
                NumberLiteral(5),
                []
            )
        ])

        with self.assertRaises(SemanticError):
            SemanticAnalyzer().analyze(program)

    def test_unary_not(self):
        program = Program([
            PrintStatement(
                UnaryExpression(
                    "NOT",
                    BooleanLiteral(True)
                )
            )
        ])

        self.assertTrue(SemanticAnalyzer().analyze(program))

    def test_string_concatenation(self):
        program = Program([
            PrintStatement(
                BinaryExpression(
                    StringLiteral("Mini"),
                    "+",
                    StringLiteral("Lang")
                )
            )
        ])

        self.assertTrue(SemanticAnalyzer().analyze(program))


if __name__ == "__main__":
    print("=" * 55)
    print("MINILANG SEMANTIC ANALYZER TEST SUITE")
    print("=" * 55)

    suite = unittest.defaultTestLoader.loadTestsFromModule(
        __import__(__name__)
    )

    result = unittest.TextTestRunner(verbosity=2).run(suite)

    print("\n" + "=" * 55)
    print("TOTAL TESTS:", result.testsRun)
    print("PASSED:", result.testsRun - len(result.failures) - len(result.errors))
    print("FAILED:", len(result.failures) + len(result.errors))
    print("=" * 55)

    if result.wasSuccessful():
        print("ALL SEMANTIC ANALYZER TESTS PASSED")
    else:
        print("SOME TESTS FAILED")
