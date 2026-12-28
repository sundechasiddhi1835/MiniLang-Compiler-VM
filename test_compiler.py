
"""
MiniLang Complete Compiler Integration Test Suite
Version: 1.0
"""

import unittest
from contextlib import redirect_stdout
from io import StringIO

from src.compiler import compile_source, run_source, CompilationError
from src.bytecode import BytecodeProgram
from src.virtual_machine import VirtualMachineError


class TestCompilerIntegration(unittest.TestCase):

    def test_compilation_returns_bytecode(self):
        result = compile_source("LET x = 10;")

        self.assertIsInstance(result, BytecodeProgram)
        self.assertGreater(len(result), 0)

    def test_simple_print(self):
        output = run_source("PRINT 10;")
        self.assertEqual(output, [10])

    def test_arithmetic_execution(self):
        output = run_source(
            "LET result = 10 + 5 * 2; PRINT result;"
        )
        self.assertEqual(output, [20])

    def test_variable_assignment(self):
        output = run_source(
            "LET x = 10; x = 25; PRINT x;"
        )
        self.assertEqual(output, [25])

    def test_string_execution(self):
        output = run_source(
            'LET message = "Hello MiniLang"; PRINT message;'
        )
        self.assertEqual(output, ["Hello MiniLang"])

    def test_if_else_execution(self):
        output = run_source(
            "IF (TRUE) { PRINT 1; } ELSE { PRINT 2; }"
        )
        self.assertEqual(output, [1])

    def test_while_loop_execution(self):
        output = run_source(
            "LET x = 0; "
            "WHILE (x < 3) { "
            "PRINT x; "
            "x = x + 1; "
            "}"
        )
        self.assertEqual(output, [0, 1, 2])

    def test_logical_expression(self):
        output = run_source(
            "IF (TRUE AND NOT FALSE) { PRINT 100; }"
        )
        self.assertEqual(output, [100])

    def test_invalid_source(self):
        with self.assertRaises(CompilationError):
            compile_source("LET x = ;")

    def test_undefined_variable(self):
        with self.assertRaises(CompilationError):
            compile_source("PRINT unknown;")

    def test_execution_step_limit(self):
        with self.assertRaises(VirtualMachineError):
            run_source(
                "WHILE (TRUE) { PRINT 1; }",
                max_steps=5
            )

    def test_program_output_is_printed(self):
        captured = StringIO()

        with redirect_stdout(captured):
            output = run_source("PRINT 50;")

        self.assertEqual(output, [50])
        self.assertIn("50", captured.getvalue())


if __name__ == "__main__":
    print("=" * 55)
    print("MINILANG COMPILER INTEGRATION TEST SUITE")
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
        print("ALL COMPILER INTEGRATION TESTS PASSED")
    else:
        print("SOME TESTS FAILED")
