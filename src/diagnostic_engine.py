
"""
MiniLang Advanced Diagnostic Engine
Version: 1.0

Provides:
- Source-code context
- Error location indicators
- Actionable suggestions
- Diagnostic severity summaries
- Structured diagnostic reports
- Human-readable report formatting

Uses the existing Stage 12 diagnostics and compiler interfaces.
"""


import re

from src.compiler import compile_with_diagnostics


class DiagnosticEngineError(Exception):
    """Raised when diagnostic analysis fails."""
    pass


class DiagnosticEngine:
    """Produces enhanced diagnostic reports for MiniLang."""

    def __init__(self):
        self.last_report = None

    def _get_value(self, diagnostic, name, default=None):
        """Read a diagnostic field safely."""

        if isinstance(diagnostic, dict):
            return diagnostic.get(name, default)

        return getattr(diagnostic, name, default)

    def _extract_location(self, diagnostic):
        """Extract line and column from a diagnostic."""

        line = self._get_value(diagnostic, "line")
        column = self._get_value(diagnostic, "column")

        message = str(
            self._get_value(diagnostic, "message", "")
        )

        if line is None:
            match = re.search(
                r"\bline\s+(\d+)",
                message,
                re.IGNORECASE
            )
            if match:
                line = int(match.group(1))

        if column is None:
            match = re.search(
                r"\bcolumn\s+(\d+)",
                message,
                re.IGNORECASE
            )
            if match:
                column = int(match.group(1))

        return line, column

    def _get_source_context(self, source_code, line, column):
        """Return the source line and a caret indicator."""

        if not isinstance(line, int):
            return None

        source_lines = source_code.splitlines()

        if line < 1 or line > len(source_lines):
            return None

        source_line = source_lines[line - 1]

        if not isinstance(column, int) or column < 1:
            column = 1

        column = min(column, len(source_line) + 1)

        return {
            "line_number": line,
            "source_line": source_line,
            "caret": " " * (column - 1) + "^"
        }

    def _get_suggestion(self, code, message):
        """Suggest a correction for common compiler errors."""

        message = str(message).lower()

        if code == "LEX001":
            if "string" in message or "quote" in message:
                return (
                    "Check that every string literal has matching "
                    "opening and closing quotation marks."
                )

            if "character" in message or "symbol" in message:
                return (
                    "Check for unsupported characters or symbols "
                    "in the source code."
                )

            return (
                "Check the spelling and format of the token "
                "near the reported location."
            )

        if code == "SYN001":
            if "semicolon" in message or "expected ';'" in message:
                return (
                    "Add a semicolon at the end of the statement."
                )

            if "brace" in message or "}" in message:
                return (
                    "Check that every opening brace has a "
                    "matching closing brace."
                )

            if "parenthes" in message or "(" in message:
                return (
                    "Check that parentheses are correctly paired."
                )

            if "expression" in message:
                return (
                    "Check the expression for a missing value, "
                    "operator or operand."
                )

            return (
                "Review the statement structure and check "
                "the expected MiniLang syntax."
            )

        if code == "SEM001":
            if "undefined" in message or "not declared" in message:
                return (
                    "Declare the variable using LET before "
                    "using or assigning it."
                )

            if "already declared" in message or "duplicate" in message:
                return (
                    "Choose a different variable name or remove "
                    "the duplicate declaration."
                )

            if "type" in message:
                return (
                    "Check that the values and expressions "
                    "use compatible data types."
                )

            if "condition" in message:
                return (
                    "Use a valid boolean expression "
                    "in the condition."
                )

            return (
                "Review the variable declaration, scope "
                "and expression types."
            )

        return (
            "Review the compiler error and check the source "
            "code near the reported location."
        )

    def _enhance_diagnostic(self, diagnostic, source_code):
        """Add source context and suggestions to a diagnostic."""

        if hasattr(diagnostic, "to_dict"):
            data = diagnostic.to_dict()
        elif isinstance(diagnostic, dict):
            data = dict(diagnostic)
        else:
            data = {
                "category": self._get_value(
                    diagnostic, "category", "COMPILATION"
                ),
                "code": self._get_value(
                    diagnostic, "code", "CMP001"
                ),
                "message": self._get_value(
                    diagnostic, "message", str(diagnostic)
                ),
                "line": self._get_value(diagnostic, "line"),
                "column": self._get_value(diagnostic, "column"),
                "severity": self._get_value(
                    diagnostic, "severity", "ERROR"
                )
            }

        code = data.get("code", "CMP001")
        message = data.get("message", "")
        line, column = self._extract_location(diagnostic)

        severity = data.get("severity", "ERROR")
        if not severity:
            severity = "ERROR"

        data["line"] = line
        data["column"] = column
        data["severity"] = str(severity).upper()
        data["suggestion"] = self._get_suggestion(
            code, message
        )
        data["source_context"] = self._get_source_context(
            source_code, line, column
        )

        return data

    def analyze(self, source_code):
        """Compile source and return an enhanced diagnostic report."""

        if not isinstance(source_code, str):
            raise DiagnosticEngineError(
                "Source code must be a string."
            )

        try:
            compilation = compile_with_diagnostics(source_code)

        except Exception as error:
            raise DiagnosticEngineError(
                "Diagnostic analysis failed: {}".format(error)
            )

        diagnostics = [
            self._enhance_diagnostic(item, source_code)
            for item in compilation.diagnostics
        ]

        error_count = sum(
            1 for item in diagnostics
            if item["severity"] == "ERROR"
        )

        warning_count = sum(
            1 for item in diagnostics
            if item["severity"] == "WARNING"
        )

        info_count = sum(
            1 for item in diagnostics
            if item["severity"] == "INFO"
        )

        result = {
            "success": compilation.success,
            "diagnostics": diagnostics,
            "summary": {
                "total": len(diagnostics),
                "errors": error_count,
                "warnings": warning_count,
                "information": info_count
            }
        }

        self.last_report = result
        return result

    def analyze_source(self, source_code):
        """Alias for analyze()."""

        return self.analyze(source_code)

    def format_report(self, report=None):
        """Format an enhanced diagnostic report as readable text."""

        if report is None:
            report = self.last_report

        if report is None:
            raise DiagnosticEngineError(
                "No diagnostic report available."
            )

        lines = [
            "=" * 65,
            "MINILANG ADVANCED DIAGNOSTIC REPORT",
            "=" * 65,
            "Compilation status: {}".format(
                "SUCCESS" if report["success"] else "FAILED"
            ),
            "",
            "DIAGNOSTIC SUMMARY",
            "-" * 65,
            "Total diagnostics: {}".format(
                report["summary"]["total"]
            ),
            "Errors: {}".format(
                report["summary"]["errors"]
            ),
            "Warnings: {}".format(
                report["summary"]["warnings"]
            ),
            "Information: {}".format(
                report["summary"]["information"]
            ),
            "",
            "DIAGNOSTIC DETAILS",
            "-" * 65
        ]

        if not report["diagnostics"]:
            lines.append("No diagnostics. Source compiled successfully.")

        for index, item in enumerate(
            report["diagnostics"], 1
        ):
            lines.append(
                "{}. [{}] {} ({})".format(
                    index,
                    item["severity"],
                    item["code"],
                    item["category"]
                )
            )

            lines.append("Message: {}".format(item["message"]))

            if item["line"] is not None:
                lines.append(
                    "Location: Line {}, Column {}".format(
                        item["line"],
                        item["column"]
                        if item["column"] is not None
                        else "Unknown"
                    )
                )

            context = item["source_context"]

            if context is not None:
                lines.append(
                    "{} | {}".format(
                        context["line_number"],
                        context["source_line"]
                    )
                )
                lines.append(
                    "  | {}".format(context["caret"])
                )

            lines.append(
                "Suggestion: {}".format(item["suggestion"])
            )
            lines.append("")

        lines.append("=" * 65)

        return "\n".join(lines)


def analyze_diagnostics(source_code):
    """Convenience function for advanced diagnostic analysis."""

    engine = DiagnosticEngine()
    return engine.analyze(source_code)
