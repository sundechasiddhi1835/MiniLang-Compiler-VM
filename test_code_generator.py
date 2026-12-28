
"""
MiniLang Code Generator Test Suite
Version: 1.0
"""

import unittest

from src.lexer import tokenize
from src.parser import parse
from src.ast_nodes import NumberLiteral
from src.intermediate_code import Instruction, IntermediateProgram
from src.code_generator import (
    CodeGenerator,
    CodeGenerationError,
    generate_intermediate_code
)


def generate_source(source):
    """Run source through lexer, parser and code generator."""
    ast = parse(tokenize(source))
    return generate_intermediate_code(ast)


class TestIntermediateCode(unittest.TestCase):

    def test_assignment_format(self):
        instruction = Instruction("ASSIGN", "x", "10")
        self.assertEqual(str(instruction), "x = 10")

    def test_binary_format(self):
        instruction = Instruction(
            "BINARY", "t1", "5", ("+", "3")
        )
        self.assertEqual(str(instruction), "t1 = 5 + 3")

    def test_unary_format(self):
        instruction = Instruction(
            "UNARY", "t1", "x", "-"
        )
        self.assertEqual(str(instruction), "t1 = -x")

    def test_print_format(self):
        instruction = Instruction("PRINT", arg1="x")
        self.assertEqual(str(instruction), "PRINT x")

    def test_label_format(self):
        instruction = Instruction("LABEL", "L1")
        self.assertEqual(str(instruction), "L1:")

    def test_goto_format(self):
        instruction = Instruction("GOTO", "L1")
        self.assertEqual(str(instruction), "GOTO L1")

    def test_if_false_format(self):
        instruction = Instruction("IF_FALSE", "L1", "condition")
        self.assertEqual(
            str(instruction), "IF_FALSE condition GOTO L1"
        )

    def test_program_storage(self):
        program = IntermediateProgram()
        program.add(Instruction("PRINT", arg1="hello"))
        self.assertEqual(len(program), 1)

    def test_program_text(self):
        program = IntermediateProgram()
        program.add(Instruction("ASSIGN", "x", "10"))
        program.add(Instruction("PRINT", arg1="x"))
        self.assertEqual(
            program.to_text(), "x = 10\nPRINT x"
        )

    def test_unknown_instruction(self):
        instruction = Instruction("INVALID")
        with self.assertRaises(ValueError):
            str(instruction)


class TestCodeGenerator(unittest.TestCase):

    def test_number_declaration(self):
        result = generate_source("LET x = 10;")
        self.assertEqual(result.to_list(), ["x = 10"])

    def test_variable_assignment(self):
        result = generate_source("LET x = 10; x = 20;")
        self.assertEqual(
            result.to_list(), ["x = 10", "x = 20"]
        )

    def test_arithmetic_expression(self):
        result = generate_source("LET result = 10 + 5;")
        self.assertEqual(
            result.to_list(),
            ["t1 = 10 + 5", "result = t1"]
        )

    def test_operator_precedence(self):
        result = generate_source(
            "LET result = (10 + 5) * 2;"
        )
        self.assertEqual(
            result.to_list(),
            [
                "t1 = 10 + 5",
                "t2 = t1 * 2",
                "result = t2"
            ]
        )

    def test_print_statement(self):
        result = generate_source("LET x = 10; PRINT x;")
        self.assertEqual(
            result.to_list(), ["x = 10", "PRINT x"]
        )

    def test_string_literal(self):
        result = generate_source('LET message = "Hello";')
        self.assertEqual(
            result.to_list(), ["message = 'Hello'"]
        )

    def test_boolean_literal(self):
        result = generate_source("LET active = TRUE;")
        self.assertEqual(
            result.to_list(), ["active = TRUE"]
        )

    def test_unary_expression(self):
        result = generate_source("LET value = -10;")
        self.assertEqual(
            result.to_list(),
            ["t1 = -10", "value = t1"]
        )

    def test_if_statement(self):
        result = generate_source(
            "IF (TRUE) { PRINT 10; }"
        )
        lines = result.to_list()
        self.assertIn("IF_FALSE TRUE GOTO L1", lines)
        self.assertIn("PRINT 10", lines)
        self.assertIn("L1:", lines)

    def test_if_else_statement(self):
        result = generate_source(
            "IF (TRUE) { PRINT 1; } ELSE { PRINT 2; }"
        )
        lines = result.to_list()
        self.assertIn("PRINT 1", lines)
        self.assertIn("PRINT 2", lines)
        self.assertIn("GOTO L2", lines)

    def test_while_statement(self):
        result = generate_source(
            "WHILE (FALSE) { PRINT 1; }"
        )
        lines = result.to_list()
        self.assertIn("L1:", lines)
        self.assertIn("IF_FALSE FALSE GOTO L2", lines)
        self.assertIn("GOTO L1", lines)
        self.assertIn("L2:", lines)

    def test_unique_temporary_variables(self):
        result = generate_source(
            "LET x = 2 + 3; LET y = 4 + 5;"
        )
        lines = result.to_list()
        self.assertIn("t1 = 2 + 3", lines)
        self.assertIn("t2 = 4 + 5", lines)

    def test_unique_labels(self):
        result = generate_source(
            "IF (TRUE) { PRINT 1; } "
            "IF (FALSE) { PRINT 2; }"
        )
        lines = result.to_list()
        labels = [line for line in lines if line.endswith(":")]
        self.assertEqual(len(labels), 2)
        self.assertEqual(len(set(labels)), 2)

    def test_invalid_ast_input(self):
        generator = CodeGenerator()
        with self.assertRaises(CodeGenerationError):
            generator.generate(NumberLiteral(10))


if __name__ == "__main__":
    print("=" * 55)
    print("MINILANG CODE GENERATOR TEST SUITE")
    print("=" * 55)

    suite = unittest.defaultTestLoader.loadTestsFromModule(
        __import__(__name__)
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)

    passed = (
        result.testsRun
        - len(result.failures)
        - len(result.errors)
    )

    print("\n" + "=" * 55)
    print("TOTAL TESTS:", result.testsRun)
    print("PASSED:", passed)
    print("FAILED:", len(result.failures) + len(result.errors))
    print("=" * 55)

    if result.wasSuccessful():
        print("ALL CODE GENERATOR TESTS PASSED")
    else:
        print("SOME TESTS FAILED")
