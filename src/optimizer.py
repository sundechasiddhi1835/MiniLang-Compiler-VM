
"""
MiniLang Bytecode Optimizer
Version: 1.1

Performs safe constant folding without changing instruction addresses.
"""


class OptimizationError(Exception):
    """Raised when bytecode optimization fails."""
    pass


class BytecodeOptimizer:
    """Optimizes bytecode while preserving program structure."""

    def __init__(self):
        self.optimizations_applied = 0

    def _fold_binary(self, operator, left, right):
        """Evaluate a binary operation using constant values."""

        if operator == "+":
            return left + right, True
        if operator == "-":
            return left - right, True
        if operator == "*":
            return left * right, True
        if operator == "/":
            if right == 0:
                return None, False
            return left / right, True
        if operator == "%":
            if right == 0:
                return None, False
            return left % right, True
        if operator == "==":
            return left == right, True
        if operator == "!=":
            return left != right, True
        if operator == ">":
            return left > right, True
        if operator == "<":
            return left < right, True
        if operator == ">=":
            return left >= right, True
        if operator == "<=":
            return left <= right, True
        if operator == "AND":
            return bool(left) and bool(right), True
        if operator == "OR":
            return bool(left) or bool(right), True

        return None, False

    def _fold_unary(self, operator, value):
        """Evaluate a unary operation using a constant value."""

        if operator == "-":
            return -value, True
        if operator == "+":
            return +value, True
        if operator == "NOT":
            return not bool(value), True

        return None, False

    def optimize(self, program):
        """Return an optimized copy of a BytecodeProgram."""

        from src.bytecode import (
            BytecodeProgram,
            BytecodeInstruction
        )

        if not isinstance(program, BytecodeProgram):
            raise OptimizationError(
                "Expected a BytecodeProgram."
            )

        optimized = BytecodeProgram()
        optimized.labels = dict(program.labels)
        self.optimizations_applied = 0

        for instruction in program.instructions:

            opcode = instruction.opcode
            operands = instruction.operands
            replacement = instruction

            try:

                if opcode == "BINARY" and len(operands) == 4:
                    target, left, operator, right = operands

                    if (
                        isinstance(left, tuple)
                        and len(left) == 2
                        and left[0] == "CONST"
                        and isinstance(right, tuple)
                        and len(right) == 2
                        and right[0] == "CONST"
                    ):
                        result, successful = self._fold_binary(
                            operator, left[1], right[1]
                        )

                        if successful:
                            replacement = BytecodeInstruction(
                                "MOVE",
                                target,
                                ("CONST", result)
                            )
                            self.optimizations_applied += 1

                elif opcode == "UNARY" and len(operands) == 3:
                    target, operator, operand = operands

                    if (
                        isinstance(operand, tuple)
                        and len(operand) == 2
                        and operand[0] == "CONST"
                    ):
                        result, successful = self._fold_unary(
                            operator, operand[1]
                        )

                        if successful:
                            replacement = BytecodeInstruction(
                                "MOVE",
                                target,
                                ("CONST", result)
                            )
                            self.optimizations_applied += 1

            except (TypeError, ValueError, ArithmeticError):
                replacement = instruction

            optimized.add(replacement)

        return optimized


def optimize_bytecode(program):
    """Convenience function for bytecode optimization."""

    optimizer = BytecodeOptimizer()
    return optimizer.optimize(program)
