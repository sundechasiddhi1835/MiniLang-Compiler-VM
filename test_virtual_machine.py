
"""
MiniLang Virtual Machine Test Suite
Version: 1.0
"""

import unittest

from src.bytecode import BytecodeInstruction, BytecodeProgram
from src.virtual_machine import (
    VirtualMachine,
    VirtualMachineError,
    execute_bytecode
)


def make_program(*instructions):
    program = BytecodeProgram()

    for instruction in instructions:
        program.add(instruction)

    return program


class TestVirtualMachine(unittest.TestCase):

    def test_move_constant(self):
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 10))
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertEqual(machine.variables["x"], 10)

    def test_move_variable(self):
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 10)),
            BytecodeInstruction("MOVE", "y", ("VAR", "x"))
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertEqual(machine.variables["y"], 10)

    def test_addition(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "result",
                ("CONST", 10), "+", ("CONST", 5)
            )
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertEqual(machine.variables["result"], 15)

    def test_subtraction(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "result",
                ("CONST", 10), "-", ("CONST", 5)
            )
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertEqual(machine.variables["result"], 5)

    def test_multiplication(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "result",
                ("CONST", 4), "*", ("CONST", 5)
            )
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertEqual(machine.variables["result"], 20)

    def test_division(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "result",
                ("CONST", 10), "/", ("CONST", 2)
            )
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertEqual(machine.variables["result"], 5)

    def test_modulo(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "result",
                ("CONST", 10), "%", ("CONST", 3)
            )
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertEqual(machine.variables["result"], 1)

    def test_division_by_zero(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "result",
                ("CONST", 10), "/", ("CONST", 0)
            )
        )

        with self.assertRaises(VirtualMachineError):
            execute_bytecode(program)

    def test_equality(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "result",
                ("CONST", 10), "==", ("CONST", 10)
            )
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertTrue(machine.variables["result"])

    def test_comparison(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "result",
                ("CONST", 10), ">", ("CONST", 5)
            )
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertTrue(machine.variables["result"])

    def test_logical_and(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "result",
                ("CONST", True), "AND", ("CONST", False)
            )
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertFalse(machine.variables["result"])

    def test_logical_or(self):
        program = make_program(
            BytecodeInstruction(
                "BINARY", "result",
                ("CONST", True), "OR", ("CONST", False)
            )
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertTrue(machine.variables["result"])

    def test_unary_minus(self):
        program = make_program(
            BytecodeInstruction(
                "UNARY", "result", "-", ("CONST", 10)
            )
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertEqual(machine.variables["result"], -10)

    def test_logical_not(self):
        program = make_program(
            BytecodeInstruction(
                "UNARY", "result", "NOT", ("CONST", True)
            )
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertFalse(machine.variables["result"])

    def test_print_output(self):
        program = make_program(
            BytecodeInstruction("PRINT", ("CONST", "Hello"))
        )
        machine = VirtualMachine()
        result = machine.execute(program)

        self.assertEqual(result, ["Hello"])

    def test_unconditional_jump(self):
        program = make_program(
            BytecodeInstruction("JUMP", 2),
            BytecodeInstruction("MOVE", "x", ("CONST", 1)),
            BytecodeInstruction("MOVE", "x", ("CONST", 2))
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertEqual(machine.variables["x"], 2)

    def test_conditional_jump(self):
        program = make_program(
            BytecodeInstruction(
                "JUMP_IF_FALSE", ("CONST", False), 2
            ),
            BytecodeInstruction("MOVE", "x", ("CONST", 1)),
            BytecodeInstruction("MOVE", "x", ("CONST", 2))
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertEqual(machine.variables["x"], 2)

    def test_return_instruction(self):
        program = make_program(
            BytecodeInstruction("RETURN", ("CONST", 99)),
            BytecodeInstruction("MOVE", "x", ("CONST", 10))
        )
        machine = VirtualMachine()
        machine.execute(program)

        self.assertEqual(machine.return_value, 99)
        self.assertNotIn("x", machine.variables)

    def test_execution_step_limit(self):
        program = make_program(
            BytecodeInstruction("JUMP", 0)
        )

        with self.assertRaises(VirtualMachineError):
            execute_bytecode(program, max_steps=5)

    def test_undefined_variable(self):
        program = make_program(
            BytecodeInstruction("PRINT", ("VAR", "missing"))
        )

        with self.assertRaises(VirtualMachineError):
            execute_bytecode(program)

    def test_invalid_program(self):
        machine = VirtualMachine()

        with self.assertRaises(VirtualMachineError):
            machine.execute("invalid")

    def test_invalid_jump_address(self):
        program = make_program(
            BytecodeInstruction("JUMP", 10)
        )

        with self.assertRaises(VirtualMachineError):
            execute_bytecode(program)


if __name__ == "__main__":
    print("=" * 55)
    print("MINILANG VIRTUAL MACHINE TEST SUITE")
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
        print("ALL VIRTUAL MACHINE TESTS PASSED")
    else:
        print("SOME TESTS FAILED")
