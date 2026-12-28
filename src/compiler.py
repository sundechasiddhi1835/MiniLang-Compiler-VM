
"""
MiniLang Compiler Pipeline
Version: 1.2

Includes structured compiler diagnostics and reports.
"""

from src.lexer import tokenize
from src.parser import parse
from src.semantic_analyzer import analyze
from src.code_generator import generate_intermediate_code
from src.bytecode_generator import generate_bytecode
from src.optimizer import optimize_bytecode
from src.virtual_machine import VirtualMachine

from src.diagnostics import (
    CompilationReport,
    diagnostic_from_exception
)


class CompilationError(Exception):
    """Raised when source compilation fails."""

    def __init__(self, message, report=None, diagnostic=None):
        super().__init__(message)
        self.report = report
        self.diagnostic = diagnostic


def compile_with_diagnostics(source_code):
    """
    Compile source code and return a structured report.

    Pipeline:
    Lexer -> Parser -> Semantic Analyzer ->
    Intermediate Code -> Bytecode -> Optimization
    """

    if not isinstance(source_code, str):

        error = TypeError("Source code must be a string.")

        diagnostic = diagnostic_from_exception(error)

        return CompilationReport(
            success=False,
            diagnostics=[diagnostic]
        )

    try:
        tokens = tokenize(source_code)
        syntax_tree = parse(tokens)

        analyze(syntax_tree)

        intermediate = generate_intermediate_code(syntax_tree)
        bytecode = generate_bytecode(intermediate)
        optimized_bytecode = optimize_bytecode(bytecode)

        return CompilationReport(
            success=True,
            diagnostics=[],
            bytecode=optimized_bytecode
        )

    except Exception as error:

        diagnostic = diagnostic_from_exception(error)

        return CompilationReport(
            success=False,
            diagnostics=[diagnostic]
        )


def compile_source(source_code):
    """Compile source code and return optimized bytecode."""

    report = compile_with_diagnostics(source_code)

    if not report.success:

        diagnostic = report.diagnostics[0]

        raise CompilationError(
            "Compilation failed: {}".format(
                diagnostic.message
            ),
            report=report,
            diagnostic=diagnostic
        )

    return report.bytecode


def run_source(source_code, max_steps=100000):
    """Compile and execute a MiniLang source program."""

    bytecode = compile_source(source_code)

    machine = VirtualMachine()

    output = machine.execute(
        bytecode,
        max_steps=max_steps
    )

    return output
