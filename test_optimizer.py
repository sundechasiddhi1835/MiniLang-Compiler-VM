
"""
MiniLang Bytecode Optimizer Test Suite
Version: 1.0
"""

import unittest

from src.bytecode import BytecodeProgram, BytecodeInstruction
from src.optimizer import (
    BytecodeOptimizer,
    OptimizationError,
    optimize_bytecode
)
from src.compiler import compile_source, run_source


def make_program(*instructions):
    program = BytecodeProgram()

    for instruction in instructions:
        program.add(instruction)

    return program


class TestBytecodeOptimizer(unittest.TestCase):

    def test_addition_constant_folding(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "t1",
                ("CONST", 10), "+", ("CONST", 20)
            )
        )

        optimizer = BytecodeOptimizer()
        result = optimizer.optimize(program)

        instruction = result.instructions[0]

        self.assertEqual(instruction.opcode, "MOVE")
        self.assertEqual(
            instruction.operands,
            ("t1", ("CONST", 30))
        )
        self.assertEqual(optimizer.optimizations_applied, 1)

    def test_multiplication_constant_folding(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "t1",
                ("CONST", 5), "*", ("CONST", 4)
            )
        )

        result = optimize_bytecode(program)

        self.assertEqual(
            result.instructions[0].operands[1],
            ("CONST", 20)
        )

    def test_comparison_constant_folding(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "t1",
                ("CONST", 10), ">", ("CONST", 5)
            )
        )

        result = optimize_bytecode(program)

        self.assertEqual(
            result.instructions[0].operands[1],
            ("CONST", True)
        )

    def test_unary_minus_folding(self):
        program = make_program(
            BytecodeInstruction(
                "UNARY", "t1", "-", ("CONST", 10)
            )
        )

        result = optimize_bytecode(program)

        self.assertEqual(
            result.instructions[0].opcode, "MOVE"
        )
        self.assertEqual(
            result.instructions[0].operands[1],
            ("CONST", -10)
        )

    def test_logical_not_folding(self):
        program = make_program(
            BytecodeInstruction(
                "UNARY", "t1", "NOT", ("CONST", True)
            )
        )

        result = optimize_bytecode(program)

        self.assertEqual(
            result.instructions[0].operands[1],
            ("CONST", False)
        )

    def test_logical_and_folding(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "t1",
                ("CONST", True), "AND", ("CONST", False)
            )
        )

        result = optimize_bytecode(program)

        self.assertEqual(
            result.instructions[0].operands[1],
            ("CONST", False)
        )

    def test_variable_expression_not_folded(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "t1",
                ("VAR", "x"), "+", ("CONST", 5)
            )
        )

        result = optimize_bytecode(program)

        self.assertEqual(
            result.instructions[0].opcode, "BINARY"
        )

    def test_division_by_zero_not_folded(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "t1",
                ("CONST", 10), "/", ("CONST", 0)
            )
        )

        result = optimize_bytecode(program)

        self.assertEqual(
            result.instructions[0].opcode, "BINARY"
        )

    def test_instruction_count_preserved(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "t1",
                ("CONST", 2), "+", ("CONST", 3)
            ),
            BytecodeInstruction("PRINT", ("VAR", "t1"))
        )

        result = optimize_bytecode(program)

        self.assertEqual(len(result), len(program))

    def test_jump_addresses_preserved(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "t1",
                ("CONST", 2), "+", ("CONST", 3)
            ),
            BytecodeInstruction("JUMP", 2),
            BytecodeInstruction("PRINT", ("VAR", "t1"))
        )
        program.labels = {"L1": 2}

        result = optimize_bytecode(program)

        self.assertEqual(result.labels["L1"], 2)
        self.assertEqual(
            result.instructions[1].operands[0], 2
        )

    def test_original_program_unchanged(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "t1",
                ("CONST", 4), "+", ("CONST", 6)
            )
        )

        optimize_bytecode(program)

        self.assertEqual(
            program.instructions[0].opcode, "BINARY"
        )

    def test_invalid_input(self):
        optimizer = BytecodeOptimizer()

        with self.assertRaises(OptimizationError):
            optimizer.optimize("invalid")

    def test_compiler_uses_optimization(self):
        result = compile_source(
            "LET x = 10 + 20; PRINT x;"
        )

        self.assertEqual(
            result.instructions[0].opcode, "MOVE"
        )
        self.assertEqual(
            result.instructions[0].operands[1],
            ("CONST", 30)
        )

    def test_optimized_program_executes_correctly(self):
        output = run_source(
            "LET x = 10 + 20; PRINT x;"
        )

        self.assertEqual(output, [30])


if __name__ == "__main__":
    print("=" * 55)
    print("MINILANG BYTECODE OPTIMIZER TEST SUITE")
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
        print("ALL OPTIMIZER TESTS PASSED")
    else:
        print("SOME TESTS FAILED")
