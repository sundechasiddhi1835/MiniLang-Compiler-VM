
"""
MiniLang Bytecode Generator Test Suite
Version: 1.0
"""

import unittest

from src.lexer import tokenize
from src.parser import parse
from src.code_generator import generate_intermediate_code
from src.intermediate_code import Instruction, IntermediateProgram
from src.bytecode import BytecodeInstruction, BytecodeProgram
from src.bytecode_generator import (
    BytecodeGenerator,
    BytecodeGenerationError,
    generate_bytecode
)


def generate_source(source):
    """Run MiniLang source through the complete front-end pipeline."""
    ast = parse(tokenize(source))
    intermediate = generate_intermediate_code(ast)
    return generate_bytecode(intermediate)


def make_intermediate(*instructions):
    """Create an intermediate program for individual tests."""
    program = IntermediateProgram()

    for instruction in instructions:
        program.add(instruction)

    return program


class TestBytecodeRepresentation(unittest.TestCase):

    def test_instruction_format(self):
        instruction = BytecodeInstruction("JUMP", 5)
        self.assertEqual(str(instruction), "JUMP 5")

    def test_instruction_without_operands(self):
        instruction = BytecodeInstruction("HALT")
        self.assertEqual(str(instruction), "HALT")

    def test_constant_operand_format(self):
        instruction = BytecodeInstruction(
            "PRINT", ("CONST", 10)
        )
        self.assertEqual(str(instruction), "PRINT 10")

    def test_variable_operand_format(self):
        instruction = BytecodeInstruction(
            "PRINT", ("VAR", "x")
        )
        self.assertEqual(str(instruction), "PRINT x")

    def test_program_storage(self):
        program = BytecodeProgram()
        program.add(BytecodeInstruction("HALT"))
        self.assertEqual(len(program), 1)

    def test_program_text(self):
        program = BytecodeProgram()
        program.add(BytecodeInstruction("JUMP", 2))
        program.add(BytecodeInstruction("HALT"))

        self.assertEqual(
            program.to_text(),
            "JUMP 2\nHALT"
        )


class TestBytecodeGenerator(unittest.TestCase):

    def test_number_assignment(self):
        result = generate_source("LET x = 10;")
        instruction = result.instructions[0]

        self.assertEqual(instruction.opcode, "MOVE")
        self.assertEqual(instruction.operands[0], "x")
        self.assertEqual(instruction.operands[1], ("CONST", 10))

    def test_float_constant(self):
        result = generate_source("LET x = 10.5;")
        self.assertEqual(
            result.instructions[0].operands[1],
            ("CONST", 10.5)
        )

    def test_string_constant(self):
        result = generate_source('LET message = "Hello";')
        self.assertEqual(
            result.instructions[0].operands[1],
            ("CONST", "Hello")
        )

    def test_boolean_constant(self):
        result = generate_source("LET active = TRUE;")
        self.assertEqual(
            result.instructions[0].operands[1],
            ("CONST", True)
        )

    def test_variable_assignment(self):
        result = generate_source(
            "LET x = 10; LET y = x;"
        )

        self.assertEqual(
            result.instructions[1].operands[1],
            ("VAR", "x")
        )

    def test_binary_operation(self):
        result = generate_source("LET x = 10 + 5;")
        instruction = result.instructions[0]

        self.assertEqual(instruction.opcode, "BINARY")
        self.assertEqual(instruction.operands[0], "t1")
        self.assertEqual(instruction.operands[1], ("CONST", 10))
        self.assertEqual(instruction.operands[2], "+")
        self.assertEqual(instruction.operands[3], ("CONST", 5))

    def test_unary_operation(self):
        result = generate_source("LET x = -10;")
        instruction = result.instructions[0]

        self.assertEqual(instruction.opcode, "UNARY")
        self.assertEqual(instruction.operands[1], "-")
        self.assertEqual(instruction.operands[2], ("CONST", 10))

    def test_print_instruction(self):
        result = generate_source("PRINT 25;")
        instruction = result.instructions[0]

        self.assertEqual(instruction.opcode, "PRINT")
        self.assertEqual(instruction.operands[0], ("CONST", 25))

    def test_if_statement(self):
        result = generate_source(
            "IF (TRUE) { PRINT 10; }"
        )

        opcodes = [item.opcode for item in result]
        self.assertIn("JUMP_IF_FALSE", opcodes)
        self.assertIn("PRINT", opcodes)

    def test_if_else_statement(self):
        result = generate_source(
            "IF (TRUE) { PRINT 1; } ELSE { PRINT 2; }"
        )

        opcodes = [item.opcode for item in result]
        self.assertIn("JUMP_IF_FALSE", opcodes)
        self.assertIn("JUMP", opcodes)
        self.assertEqual(opcodes.count("PRINT"), 2)

    def test_while_statement(self):
        result = generate_source(
            "WHILE (FALSE) { PRINT 1; }"
        )

        opcodes = [item.opcode for item in result]
        self.assertIn("JUMP_IF_FALSE", opcodes)
        self.assertIn("JUMP", opcodes)

    def test_jump_address_resolution(self):
        intermediate = make_intermediate(
            Instruction("GOTO", "L1"),
            Instruction("LABEL", "L1"),
            Instruction("PRINT", arg1="10")
        )

        result = generate_bytecode(intermediate)

        self.assertEqual(
            result.instructions[0].opcode, "JUMP"
        )
        self.assertEqual(
            result.instructions[0].operands[0], 1
        )
        self.assertEqual(result.labels["L1"], 1)

    def test_duplicate_label_error(self):
        intermediate = make_intermediate(
            Instruction("LABEL", "L1"),
            Instruction("LABEL", "L1")
        )

        with self.assertRaises(BytecodeGenerationError):
            generate_bytecode(intermediate)

    def test_undefined_label_error(self):
        intermediate = make_intermediate(
            Instruction("GOTO", "L9")
        )

        with self.assertRaises(BytecodeGenerationError):
            generate_bytecode(intermediate)

    def test_invalid_input_error(self):
        generator = BytecodeGenerator()

        with self.assertRaises(BytecodeGenerationError):
            generator.generate("invalid input")

    def test_unsupported_instruction_error(self):
        intermediate = make_intermediate(
            Instruction("INVALID")
        )

        with self.assertRaises(BytecodeGenerationError):
            generate_bytecode(intermediate)


if __name__ == "__main__":
    print("=" * 55)
    print("MINILANG BYTECODE GENERATOR TEST SUITE")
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
        print("ALL BYTECODE GENERATOR TESTS PASSED")
    else:
        print("SOME TESTS FAILED")
