
"""
MiniLang Compiler Analysis Engine
Version: 1.2

Analyzes:
Source -> AST -> TAC -> Bytecode -> Optimized Bytecode
"""

from src.lexer import tokenize
from src.parser import parse
from src.semantic_analyzer import analyze
from src.code_generator import generate_intermediate_code
from src.bytecode_generator import generate_bytecode
from src.optimizer import BytecodeOptimizer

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
    Variable,
    ASTNode
)


class CompilerAnalysisError(Exception):
    pass


def _describe_node(node):
    """Return a label and normalized child structure."""

    if isinstance(node, Program):
        return "Program", node.statements

    if isinstance(node, VariableDeclaration):
        return "VariableDeclaration: {}".format(node.name), [node.value]

    if isinstance(node, Assignment):
        return "Assignment: {}".format(node.name), [node.value]

    if isinstance(node, PrintStatement):
        return "PrintStatement", [node.expression]

    if isinstance(node, IfStatement):
        children = [
            ("Condition", node.condition),
            ("Then Branch", node.then_branch)
        ]

        if node.else_branch is not None:
            children.append(("Else Branch", node.else_branch))

        return "IfStatement", children

    if isinstance(node, WhileStatement):
        return "WhileStatement", [
            ("Condition", node.condition),
            ("Loop Body", node.body)
        ]

    if isinstance(node, BinaryExpression):
        return "BinaryExpression: {}".format(node.operator), [
            node.left,
            node.right
        ]

    if isinstance(node, UnaryExpression):
        return "UnaryExpression: {}".format(node.operator), [
            node.operand
        ]

    if isinstance(node, NumberLiteral):
        return "NumberLiteral: {}".format(repr(node.value)), []

    if isinstance(node, StringLiteral):
        return "StringLiteral: {}".format(repr(node.value)), []

    if isinstance(node, BooleanLiteral):
        return "BooleanLiteral: {}".format(node.value), []

    if isinstance(node, Variable):
        return "Variable: {}".format(node.name), []

    raise CompilerAnalysisError(
        "Unknown AST node: {}".format(type(node).__name__)
    )


def _render_ast(node, depth=0):
    """Render AST nodes and statement lists recursively."""

    lines = []

    def visit(current, level):

        if current is None:
            return

        if isinstance(current, list):
            for item in current:
                visit(item, level)
            return

        if not isinstance(current, ASTNode):
            raise CompilerAnalysisError(
                "Unsupported AST child: {}".format(type(current).__name__)
            )

        label, children = _describe_node(current)

        lines.append("{}{}".format("  " * level, label))

        for child in children:

            if isinstance(child, tuple):
                group_name, group_content = child

                lines.append(
                    "{}{}".format("  " * (level + 1), group_name)
                )

                visit(group_content, level + 2)

            else:
                visit(child, level + 1)

    visit(node, depth)

    return "\n".join(lines)


def _count_ast_nodes(node):
    """Count actual AST nodes, including nodes inside statement lists."""

    if node is None:
        return 0

    if isinstance(node, list):
        return sum(_count_ast_nodes(item) for item in node)

    if not isinstance(node, ASTNode):
        return 0

    _, children = _describe_node(node)

    total = 1

    for child in children:

        if isinstance(child, tuple):
            _, group_content = child
            total += _count_ast_nodes(group_content)

        else:
            total += _count_ast_nodes(child)

    return total


def _numbered_instructions(instructions):
    """Format instructions with zero-based addresses."""

    if not instructions:
        return "No instructions generated."

    return "\n".join(
        "{:04d}: {}".format(index, instruction)
        for index, instruction in enumerate(instructions)
    )


class CompilerAnalysisReport:
    """Stores all compiler analysis stages."""

    def __init__(
        self,
        source_code,
        tokens,
        syntax_tree,
        intermediate,
        bytecode,
        optimized_bytecode,
        optimizations_applied
    ):
        self.source_code = source_code
        self.tokens = tokens
        self.syntax_tree = syntax_tree
        self.intermediate = intermediate
        self.bytecode = bytecode
        self.optimized_bytecode = optimized_bytecode
        self.optimizations_applied = optimizations_applied

        self.ast_text = _render_ast(syntax_tree)

        self.statistics = {
            "token_count": len(tokens),
            "ast_node_count": _count_ast_nodes(syntax_tree),
            "tac_instruction_count": len(intermediate),
            "bytecode_instruction_count": len(bytecode),
            "optimized_instruction_count": len(optimized_bytecode),
            "optimizations_applied": optimizations_applied
        }

    def to_text(self):
        """Generate the complete analysis report."""

        sections = [
            "=" * 70,
            "MINILANG COMPILER ANALYSIS REPORT",
            "=" * 70,
            "",
            "1. SOURCE PROGRAM",
            "-" * 70,
            self.source_code,
            "",
            "2. ABSTRACT SYNTAX TREE (AST)",
            "-" * 70,
            self.ast_text,
            "",
            "3. THREE-ADDRESS CODE (TAC)",
            "-" * 70,
            _numbered_instructions(self.intermediate.instructions),
            "",
            "4. ORIGINAL BYTECODE",
            "-" * 70,
            _numbered_instructions(self.bytecode.instructions),
            "",
            "5. OPTIMIZED BYTECODE",
            "-" * 70,
            _numbered_instructions(
                self.optimized_bytecode.instructions
            ),
            "",
            "6. COMPILER STATISTICS",
            "-" * 70
        ]

        for key, value in self.statistics.items():
            sections.append(
                "{}: {}".format(key.replace("_", " ").title(), value)
            )

        sections.extend([
            "",
            "=" * 70,
            "END OF COMPILER ANALYSIS REPORT",
            "=" * 70
        ])

        return "\n".join(sections)

    def to_dict(self):
        """Return analysis data as a dictionary."""

        return {
            "source_code": self.source_code,
            "ast": self.ast_text,
            "tac": self.intermediate.to_list(),
            "bytecode": self.bytecode.to_list(),
            "optimized_bytecode": self.optimized_bytecode.to_list(),
            "statistics": dict(self.statistics)
        }


def analyze_source(source_code):
    """Analyze source code through every compiler stage."""

    if not isinstance(source_code, str):
        raise CompilerAnalysisError(
            "Source code must be a string."
        )

    try:
        tokens = tokenize(source_code)
        syntax_tree = parse(tokens)

        analyze(syntax_tree)

        intermediate = generate_intermediate_code(syntax_tree)
        bytecode = generate_bytecode(intermediate)

        optimizer = BytecodeOptimizer()
        optimized_bytecode = optimizer.optimize(bytecode)

        return CompilerAnalysisReport(
            source_code,
            tokens,
            syntax_tree,
            intermediate,
            bytecode,
            optimized_bytecode,
            optimizer.optimizations_applied
        )

    except Exception as error:
        raise CompilerAnalysisError(
            "Compiler analysis failed: {}".format(error)
        ) from error
