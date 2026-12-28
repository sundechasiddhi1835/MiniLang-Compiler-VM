
"""
MiniLang Compiler Analysis Test Suite
Version: 1.1
"""

import unittest

from src.compiler_analysis import (
    analyze_source,
    CompilerAnalysisError,
    CompilerAnalysisReport
)


SAMPLE_PROGRAM = """
LET x = 2 + 3;
LET y = x * 4;
PRINT y;
"""


class TestCompilerAnalysis(unittest.TestCase):

    def setUp(self):
        self.report = analyze_source(SAMPLE_PROGRAM)

    def test_analysis_returns_report(self):
        self.assertIsInstance(
            self.report,
            CompilerAnalysisReport
        )

    def test_source_is_preserved(self):
        self.assertEqual(
            self.report.source_code,
            SAMPLE_PROGRAM
        )

    def test_ast_generation(self):
        self.assertIn("Program", self.report.ast_text)
        self.assertIn("VariableDeclaration", self.report.ast_text)
        self.assertIn("BinaryExpression", self.report.ast_text)

    def test_ast_node_count(self):
        self.assertGreater(
            self.report.statistics["ast_node_count"], 0
        )

    def test_tac_generation(self):
        self.assertGreater(len(self.report.intermediate), 0)

        operations = [
            instruction.operation
            for instruction in self.report.intermediate.instructions
        ]

        self.assertIn("BINARY", operations)

    def test_bytecode_generation(self):
        self.assertGreater(len(self.report.bytecode), 0)

    def test_optimized_bytecode_generation(self):
        self.assertGreater(
            len(self.report.optimized_bytecode), 0
        )

    def test_optimization_preserves_instruction_count(self):
        self.assertEqual(
            len(self.report.bytecode),
            len(self.report.optimized_bytecode)
        )

    def test_optimizations_are_applied(self):
        self.assertGreater(
            self.report.statistics["optimizations_applied"], 0
        )

    def test_statistics(self):
        statistics = self.report.statistics

        self.assertGreater(statistics["token_count"], 0)
        self.assertGreater(statistics["ast_node_count"], 0)
        self.assertGreater(statistics["tac_instruction_count"], 0)
        self.assertGreater(statistics["bytecode_instruction_count"], 0)

    def test_report_generation(self):
        text = self.report.to_text()

        self.assertIn("SOURCE PROGRAM", text)
        self.assertIn("ABSTRACT SYNTAX TREE", text)
        self.assertIn("THREE-ADDRESS CODE", text)
        self.assertIn("ORIGINAL BYTECODE", text)
        self.assertIn("OPTIMIZED BYTECODE", text)
        self.assertIn("COMPILER STATISTICS", text)

    def test_dictionary_export(self):
        data = self.report.to_dict()

        self.assertIn("source_code", data)
        self.assertIn("ast", data)
        self.assertIn("tac", data)
        self.assertIn("bytecode", data)
        self.assertIn("optimized_bytecode", data)
        self.assertIn("statistics", data)

    def test_invalid_source_type(self):
        with self.assertRaises(CompilerAnalysisError):
            analyze_source(123)

    def test_invalid_source_syntax(self):
        with self.assertRaises(CompilerAnalysisError):
            analyze_source("LET x = ;")

    def test_undefined_variable(self):
        with self.assertRaises(CompilerAnalysisError):
            analyze_source("PRINT unknown;")


if __name__ == "__main__":
    print("=" * 55)
    print("MINILANG COMPILER ANALYSIS TEST SUITE")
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
        print("ALL COMPILER ANALYSIS TESTS PASSED")
    else:
        print("SOME TESTS FAILED")
