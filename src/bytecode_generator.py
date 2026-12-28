
"""
MiniLang Bytecode Generator
Version: 1.0

Converts Three-Address Code into register-based bytecode.
"""

import ast

from src.intermediate_code import IntermediateProgram
from src.bytecode import BytecodeInstruction, BytecodeProgram


class BytecodeGenerationError(Exception):
    """Raised when bytecode generation fails."""
    pass


class BytecodeGenerator:
    """Converts intermediate instructions into bytecode."""

    def __init__(self):
        self.bytecode = BytecodeProgram()

    def _make_operand(self, value):
        """Convert a TAC value into a constant or variable operand."""

        if value is None:
            raise BytecodeGenerationError(
                "An instruction contains a missing operand."
            )

        if value == "TRUE":
            return ("CONST", True)

        if value == "FALSE":
            return ("CONST", False)

        try:
            parsed = ast.literal_eval(value)

            if isinstance(parsed, (int, float, str, bool)):
                return ("CONST", parsed)

        except (ValueError, SyntaxError, TypeError):
            pass

        return ("VAR", value)

    def _find_labels(self, intermediate):
        """Find label addresses before translating jump instructions."""

        labels = {}
        address = 0

        for instruction in intermediate:
            if instruction.operation == "LABEL":
                label = instruction.result

                if label in labels:
                    raise BytecodeGenerationError(
                        "Duplicate label: {}".format(label)
                    )

                labels[label] = address
            else:
                address += 1

        return labels

    def _get_target(self, label):
        """Return the bytecode address associated with a label."""

        if label not in self.bytecode.labels:
            raise BytecodeGenerationError(
                "Undefined jump label: {}".format(label)
            )

        return self.bytecode.labels[label]

    def generate(self, intermediate):
        """Generate bytecode from an IntermediateProgram."""

        if not isinstance(intermediate, IntermediateProgram):
            raise BytecodeGenerationError(
                "Expected an IntermediateProgram."
            )

        self.bytecode = BytecodeProgram()
        self.bytecode.labels = self._find_labels(intermediate)

        for instruction in intermediate:
            operation = instruction.operation

            if operation == "LABEL":
                continue

            elif operation == "ASSIGN":
                source = self._make_operand(instruction.arg1)

                self.bytecode.add(
                    BytecodeInstruction(
                        "MOVE",
                        instruction.result,
                        source
                    )
                )

            elif operation == "BINARY":
                operator, right_value = instruction.arg2

                left = self._make_operand(instruction.arg1)
                right = self._make_operand(right_value)

                self.bytecode.add(
                    BytecodeInstruction(
                        "BINARY",
                        instruction.result,
                        left,
                        operator,
                        right
                    )
                )

            elif operation == "UNARY":
                operand = self._make_operand(instruction.arg1)
                operator = instruction.arg2

                self.bytecode.add(
                    BytecodeInstruction(
                        "UNARY",
                        instruction.result,
                        operator,
                        operand
                    )
                )

            elif operation == "PRINT":
                operand = self._make_operand(instruction.arg1)

                self.bytecode.add(
                    BytecodeInstruction("PRINT", operand)
                )

            elif operation == "GOTO":
                target = self._get_target(instruction.result)

                self.bytecode.add(
                    BytecodeInstruction("JUMP", target)
                )

            elif operation == "IF_FALSE":
                condition = self._make_operand(instruction.arg1)
                target = self._get_target(instruction.result)

                self.bytecode.add(
                    BytecodeInstruction(
                        "JUMP_IF_FALSE",
                        condition,
                        target
                    )
                )

            elif operation == "IF_TRUE":
                condition = self._make_operand(instruction.arg1)
                target = self._get_target(instruction.result)

                self.bytecode.add(
                    BytecodeInstruction(
                        "JUMP_IF_TRUE",
                        condition,
                        target
                    )
                )

            elif operation == "RETURN":
                operand = self._make_operand(instruction.arg1)

                self.bytecode.add(
                    BytecodeInstruction("RETURN", operand)
                )

            else:
                raise BytecodeGenerationError(
                    "Unsupported intermediate operation: {}".format(
                        operation
                    )
                )

        return self.bytecode


def generate_bytecode(intermediate):
    """Convenience function for bytecode generation."""

    generator = BytecodeGenerator()
    return generator.generate(intermediate)
