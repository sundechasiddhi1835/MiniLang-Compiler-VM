
"""
MiniLang Execution Debugger Test Suite
Version: 1.0
"""

import unittest
from contextlib import redirect_stdout
from io import StringIO

from src.bytecode import BytecodeInstruction, BytecodeProgram
from src.virtual_machine import VirtualMachine, VirtualMachineError


def make_program(*instructions):
    program = BytecodeProgram()

    for instruction in instructions:
        program.add(instruction)

    return program


class TestExecutionDebugger(unittest.TestCase):

    def test_load_program(self):
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 10))
        )

        machine = VirtualMachine()
        machine.load_program(program)

        self.assertEqual(machine.program_counter, 0)
        self.assertEqual(machine.steps_executed, 0)
        self.assertFalse(machine.halted)

    def test_single_step_execution(self):
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 10)),
            BytecodeInstruction("MOVE", "y", ("CONST", 20))
        )

        machine = VirtualMachine()
        machine.load_program(program)

        result = machine.step()

        self.assertTrue(result)
        self.assertEqual(machine.variables["x"], 10)
        self.assertNotIn("y", machine.variables)
        self.assertEqual(machine.program_counter, 1)

    def test_multiple_steps(self):
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 10)),
            BytecodeInstruction("MOVE", "y", ("CONST", 20))
        )

        machine = VirtualMachine()
        machine.load_program(program)

        machine.step()
        machine.step()

        self.assertEqual(machine.variables["x"], 10)
        self.assertEqual(machine.variables["y"], 20)
        self.assertTrue(machine.halted)

    def test_step_after_completion(self):
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 5))
        )

        machine = VirtualMachine()
        machine.load_program(program)

        machine.step()

        self.assertFalse(machine.step())

    def test_execution_history(self):
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 10)),
            BytecodeInstruction("MOVE", "y", ("CONST", 20))
        )

        machine = VirtualMachine()
        machine.execute(program)

        history = machine.get_execution_history()

        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["pc_before"], 0)
        self.assertEqual(history[1]["pc_before"], 1)

    def test_memory_snapshots(self):
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 10)),
            BytecodeInstruction("MOVE", "x", ("CONST", 25))
        )

        machine = VirtualMachine()
        machine.execute(program)

        history = machine.get_execution_history()

        self.assertEqual(history[0]["memory"]["x"], 10)
        self.assertEqual(history[1]["memory"]["x"], 25)

    def test_current_memory_snapshot(self):
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 50))
        )

        machine = VirtualMachine()
        machine.execute(program)

        snapshot = machine.get_memory_snapshot()

        self.assertEqual(snapshot, {"x": 50})

    def test_program_counter_history(self):
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 1)),
            BytecodeInstruction("MOVE", "y", ("CONST", 2))
        )

        machine = VirtualMachine()
        machine.execute(program)

        history = machine.get_execution_history()

        self.assertEqual(history[0]["pc_before"], 0)
        self.assertEqual(history[0]["pc_after"], 1)
        self.assertEqual(history[1]["pc_before"], 1)
        self.assertEqual(history[1]["pc_after"], 2)

    def test_trace_mode(self):
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 10))
        )

        machine = VirtualMachine()
        captured = StringIO()

        with redirect_stdout(captured):
            machine.execute(program, trace=True)

        self.assertIn("[TRACE]", captured.getvalue())
        self.assertIn("MOVE", captured.getvalue())

    def test_execution_report(self):
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 10))
        )

        machine = VirtualMachine()
        machine.execute(program)

        report = machine.get_execution_report()

        self.assertIn("EXECUTION REPORT", report)
        self.assertIn("EXECUTION HISTORY", report)
        self.assertIn("FINAL MEMORY", report)
        self.assertIn("'x': 10", report)

    def test_history_is_independent_copy(self):
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 10))
        )

        machine = VirtualMachine()
        machine.execute(program)

        history = machine.get_execution_history()
        history[0]["memory"]["x"] = 999

        self.assertEqual(machine.variables["x"], 10)

    def test_execution_reset(self):
        first = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 10))
        )

        second = make_program(
            BytecodeInstruction("MOVE", "y", ("CONST", 20))
        )

        machine = VirtualMachine()
        machine.execute(first)
        machine.execute(second)

        self.assertNotIn("x", machine.variables)
        self.assertEqual(machine.variables["y"], 20)
        self.assertEqual(machine.steps_executed, 1)
        self.assertEqual(len(machine.history), 1)

    def test_step_limit(self):
        program = make_program(
            BytecodeInstruction("JUMP", 0)
        )

        machine = VirtualMachine()
        machine.load_program(program, max_steps=3)

        machine.step()
        machine.step()
        machine.step()

        with self.assertRaises(VirtualMachineError):
            machine.step()

    def test_invalid_program_loading(self):
        machine = VirtualMachine()

        with self.assertRaises(VirtualMachineError):
            machine.load_program("invalid")

    def test_step_without_program(self):
        machine = VirtualMachine()

        with self.assertRaises(VirtualMachineError):
            machine.step()

    def test_invalid_step_limit(self):
        machine = VirtualMachine()
        program = make_program(
            BytecodeInstruction("MOVE", "x", ("CONST", 1))
        )

        with self.assertRaises(VirtualMachineError):
            machine.load_program(program, max_steps=0)

    def test_return_instruction_debugging(self):
        program = make_program(
            BytecodeInstruction("RETURN", ("CONST", 99)),
            BytecodeInstruction("MOVE", "x", ("CONST", 10))
        )

        machine = VirtualMachine()
        machine.load_program(program)

        machine.step()

        self.assertEqual(machine.return_value, 99)
        self.assertTrue(machine.halted)
        self.assertNotIn("x", machine.variables)
        self.assertEqual(len(machine.history), 1)


if __name__ == "__main__":
    print("=" * 55)
    print("MINILANG EXECUTION DEBUGGER TEST SUITE")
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
        print("ALL DEBUGGER TESTS PASSED")
    else:
        print("SOME TESTS FAILED")
