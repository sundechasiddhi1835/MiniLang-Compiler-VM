
"""
MiniLang Compiler Diagnostics Test Suite
Version: 1.0
"""

import unittest

from src.compiler import (
    compile_source,
    compile_with_diagnostics,
    CompilationError
)

from src.diagnostics import (
    Diagnostic,
    CompilationReport
)


class TestDiagnostic(unittest.TestCase):

    def test_diagnostic_creation(self):
        item = Diagnostic(
            "LEXICAL",
            "LEX001",
            "Invalid character",
            2,
            5
        )

        self.assertEqual(item.category, "LEXICAL")
        self.assertEqual(item.code, "LEX001")
        self.assertEqual(item.line, 2)
        self.assertEqual(item.column, 5)

    def test_diagnostic_format(self):
        item = Diagnostic(
            "SYNTAX",
            "SYN001",
            "Missing semicolon",
            3,
            8
        )

        result = item.format()

        self.assertIn("SYN001", result)
        self.assertIn("line 3", result)
        self.assertIn("column 8", result)

    def test_diagnostic_dictionary(self):
        item = Diagnostic(
            "SEMANTIC",
            "SEM001",
            "Unknown variable"
        )

        result = item.to_dict()

        self.assertEqual(result["category"], "SEMANTIC")
        self.assertEqual(result["code"], "SEM001")
        self.assertIsNone(result["line"])

    def test_report_success(self):
        report = CompilationReport(True)

        self.assertTrue(report.success)
        self.assertEqual(len(report.diagnostics), 0)

    def test_report_failure(self):
        item = Diagnostic(
            "LEXICAL",
            "LEX001",
            "Invalid character"
        )

        report = CompilationReport(
            False,
            [item]
        )

        self.assertFalse(report.success)
        self.assertEqual(len(report.diagnostics), 1)

    def test_report_format(self):
        item = Diagnostic(
            "SYNTAX",
            "SYN001",
            "Unexpected token",
            1,
            4
        )

        report = CompilationReport(False, [item])
        result = report.format()

        self.assertIn("MINILANG COMPILATION REPORT", result)
        self.assertIn("Status: FAILED", result)
        self.assertIn("SYN001", result)

    def test_report_dictionary(self):
        report = CompilationReport(True)
        result = report.to_dict()

        self.assertTrue(result["success"])
        self.assertEqual(result["diagnostic_count"], 0)

    def test_valid_compilation_report(self):
        report = compile_with_diagnostics(
            'LET x = 10; PRINT x;'
        )

        self.assertTrue(report.success)
        self.assertIsNotNone(report.bytecode)
        self.assertEqual(len(report.diagnostics), 0)

    def test_lexical_error_classification(self):
        report = compile_with_diagnostics(
            "PRINT @;"
        )

        self.assertFalse(report.success)

        diagnostic = report.diagnostics[0]

        self.assertEqual(diagnostic.category, "LEXICAL")
        self.assertEqual(diagnostic.code, "LEX001")

    def test_lexical_error_location(self):
        report = compile_with_diagnostics(
            "LET x = 10;\nPRINT @;"
        )

        diagnostic = report.diagnostics[0]

        self.assertEqual(diagnostic.line, 2)
        self.assertEqual(diagnostic.column, 7)

    def test_syntax_error_classification(self):
        report = compile_with_diagnostics(
            "LET x = ;"
        )

        self.assertFalse(report.success)

        diagnostic = report.diagnostics[0]

        self.assertEqual(diagnostic.category, "SYNTAX")
        self.assertEqual(diagnostic.code, "SYN001")

    def test_syntax_error_location(self):
        report = compile_with_diagnostics(
            "LET x = 10\nPRINT x;"
        )

        diagnostic = report.diagnostics[0]

        self.assertIsNotNone(diagnostic.line)
        self.assertIsNotNone(diagnostic.column)

    def test_semantic_error_classification(self):
        report = compile_with_diagnostics(
            "PRINT unknown;"
        )

        self.assertFalse(report.success)

        diagnostic = report.diagnostics[0]

        self.assertEqual(diagnostic.category, "SEMANTIC")
        self.assertEqual(diagnostic.code, "SEM001")

    def test_invalid_source_type(self):
        report = compile_with_diagnostics(None)

        self.assertFalse(report.success)

        self.assertEqual(
            report.diagnostics[0].category,
            "COMPILATION"
        )

    def test_compile_source_raises_structured_error(self):
        with self.assertRaises(CompilationError) as context:
            compile_source("PRINT unknown;")

        error = context.exception

        self.assertIsNotNone(error.report)
        self.assertIsNotNone(error.diagnostic)
        self.assertEqual(
            error.diagnostic.category,
            "SEMANTIC"
        )


if __name__ == "__main__":

    print("=" * 55)
    print("MINILANG DIAGNOSTICS TEST SUITE")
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
        print("ALL DIAGNOSTICS TESTS PASSED")
    else:
        print("SOME TESTS FAILED")
