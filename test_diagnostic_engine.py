
"""
Stage 16: Advanced Diagnostic Engine Tests

Tests enhanced compiler diagnostics, source context,
suggestions, severity levels, and report formatting.
"""

import unittest

from src.diagnostic_engine import (
    DiagnosticEngine,
    DiagnosticEngineError,
    analyze_diagnostics,
)


class TestDiagnosticEngine(unittest.TestCase):

    def setUp(self):
        self.engine = DiagnosticEngine()

    def test_valid_source(self):
        source = 'LET x = 10;\nPRINT x;'
        report = self.engine.analyze(source)

        self.assertTrue(report["success"])
        self.assertEqual(report["diagnostics"], [])

    def test_lexical_error_code(self):
        source = 'LET x = "hello;'
        report = self.engine.analyze(source)

        self.assertFalse(report["success"])
        self.assertTrue(
            any(d["code"] == "LEX001"
                for d in report["diagnostics"])
        )

    def test_syntax_error_code(self):
        source = "LET x = ;"
        report = self.engine.analyze(source)

        self.assertFalse(report["success"])
        self.assertTrue(
            any(d["code"] == "SYN001"
                for d in report["diagnostics"])
        )

    def test_semantic_error_code(self):
        source = "PRINT missing;"
        report = self.engine.analyze(source)

        self.assertFalse(report["success"])
        self.assertTrue(
            any(d["code"] == "SEM001"
                for d in report["diagnostics"])
        )

    def test_severity_present(self):
        report = self.engine.analyze("PRINT missing;")

        self.assertIn(
            "severity",
            report["diagnostics"][0]
        )

    def test_suggestion_present(self):
        report = self.engine.analyze("PRINT missing;")

        diagnostic = report["diagnostics"][0]
        self.assertIn("suggestion", diagnostic)
        self.assertTrue(diagnostic["suggestion"])

    def test_semantic_suggestion_mentions_declaration(self):
        report = self.engine.analyze("PRINT missing;")

        suggestion = (
            report["diagnostics"][0]["suggestion"].lower()
        )

        self.assertIn("declar", suggestion)

    def test_source_context_helper(self):
        source = "LET x = 10;\nPRINT x;"

        context = self.engine._get_source_context(
            source, 1, 5
        )

        self.assertIsNotNone(context)
        self.assertEqual(context["line_number"], 1)
        self.assertIn("LET x = 10;", context["source_line"])
        self.assertTrue(context["caret"])

    def test_summary_counts(self):
        report = self.engine.analyze("PRINT missing;")

        summary = report["summary"]

        self.assertEqual(
            summary["total"],
            len(report["diagnostics"])
        )

        self.assertGreaterEqual(summary["errors"], 1)

        self.assertEqual(
            summary["total"],
            summary["errors"]
            + summary["warnings"]
            + summary["information"]
        )

    def test_formatted_report(self):
        report = self.engine.analyze("PRINT missing;")

        formatted = self.engine.format_report(report)

        self.assertIsInstance(formatted, str)
        self.assertTrue(len(formatted) > 0)
        self.assertIn("SEM001", formatted)

    def test_format_report_uses_last_report(self):
        self.engine.analyze("PRINT missing;")

        formatted = self.engine.format_report()

        self.assertIsInstance(formatted, str)
        self.assertIn("SEM001", formatted)

    def test_analyze_source_alias(self):
        source = "LET x = 5;\nPRINT x;"
        report = self.engine.analyze_source(source)

        self.assertTrue(report["success"])

    def test_convenience_function(self):
        report = analyze_diagnostics("PRINT missing;")

        self.assertIsInstance(report, dict)
        self.assertIn("diagnostics", report)
        self.assertIn("summary", report)

    def test_invalid_source_type(self):
        with self.assertRaises(DiagnosticEngineError):
            self.engine.analyze(123)

    def test_format_without_analysis(self):
        with self.assertRaises(DiagnosticEngineError):
            self.engine.format_report()


if __name__ == "__main__":
    unittest.main(verbosity=2)
