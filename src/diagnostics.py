
"""
MiniLang Compiler Diagnostics
Version: 1.0

Provides structured compilation diagnostics and reports.
"""

import re


class Diagnostic:
    """Stores one structured compiler diagnostic."""

    def __init__(
        self,
        category,
        code,
        message,
        line=None,
        column=None,
        severity="ERROR"
    ):
        self.category = category
        self.code = code
        self.message = message
        self.line = line
        self.column = column
        self.severity = severity

    def format(self):
        """Return a readable diagnostic message."""

        location = ""

        if self.line is not None and self.column is not None:
            location = " at line {}, column {}".format(
                self.line, self.column
            )
        elif self.line is not None:
            location = " at line {}".format(self.line)

        return "[{}] {}{}: {}".format(
            self.code,
            self.category,
            location,
            self.message
        )

    def to_dict(self):
        """Return diagnostic information as a dictionary."""

        return {
            "category": self.category,
            "code": self.code,
            "message": self.message,
            "line": self.line,
            "column": self.column,
            "severity": self.severity
        }

    def __str__(self):
        return self.format()


class CompilationReport:
    """Stores the result of a compilation attempt."""

    def __init__(
        self,
        success,
        diagnostics=None,
        bytecode=None
    ):
        self.success = success
        self.diagnostics = diagnostics or []
        self.bytecode = bytecode

    def add_diagnostic(self, diagnostic):
        self.diagnostics.append(diagnostic)
        self.success = False

    def format(self):
        """Create a readable compilation report."""

        lines = [
            "MINILANG COMPILATION REPORT",
            "=" * 35
        ]

        if self.success:
            lines.append("Status: SUCCESS")
            lines.append("Compilation completed successfully.")
        else:
            lines.append("Status: FAILED")
            lines.append(
                "Errors detected: {}".format(
                    len(self.diagnostics)
                )
            )

            for index, diagnostic in enumerate(
                self.diagnostics, start=1
            ):
                lines.append("")
                lines.append(
                    "{}. {}".format(index, diagnostic.format())
                )

        lines.append("=" * 35)

        return "\n".join(lines)

    def to_dict(self):
        return {
            "success": self.success,
            "diagnostic_count": len(self.diagnostics),
            "diagnostics": [
                item.to_dict() for item in self.diagnostics
            ]
        }

    def __str__(self):
        return self.format()


def diagnostic_from_exception(error):
    """Convert a compiler exception into a Diagnostic."""

    from src.lexer import LexicalError
    from src.parser import ParseError
    from src.semantic_analyzer import SemanticError

    if isinstance(error, LexicalError):
        category = "LEXICAL"
        code = "LEX001"

    elif isinstance(error, ParseError):
        category = "SYNTAX"
        code = "SYN001"

    elif isinstance(error, SemanticError):
        category = "SEMANTIC"
        code = "SEM001"

    else:
        category = "COMPILATION"
        code = "CMP001"

    line = None
    column = None

    # Extract source location from existing error messages.

    match = re.search(
        r"line\s+(\d+),\s*column\s+(\d+)",
        str(error),
        re.IGNORECASE
    )

    if match:
        line = int(match.group(1))
        column = int(match.group(2))

    return Diagnostic(
        category=category,
        code=code,
        message=str(error),
        line=line,
        column=column
    )
