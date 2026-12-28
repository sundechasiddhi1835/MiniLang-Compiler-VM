
"""
MiniLang Bytecode Representation
Version: 1.0
"""


class BytecodeInstruction:
    """Represents one executable bytecode instruction."""

    def __init__(self, opcode, *operands):
        self.opcode = opcode
        self.operands = operands

    def __str__(self):
        formatted = []

        for operand in self.operands:
            if isinstance(operand, tuple):
                kind, value = operand

                if kind == "CONST":
                    formatted.append(repr(value))
                else:
                    formatted.append(str(value))
            else:
                formatted.append(str(operand))

        if formatted:
            return "{} {}".format(
                self.opcode, ", ".join(formatted)
            )

        return self.opcode


class BytecodeProgram:
    """Stores bytecode instructions and resolved label addresses."""

    def __init__(self):
        self.instructions = []
        self.labels = {}

    def add(self, instruction):
        self.instructions.append(instruction)
        return instruction

    def to_list(self):
        return [str(item) for item in self.instructions]

    def to_text(self):
        return "\n".join(self.to_list())

    def __len__(self):
        return len(self.instructions)

    def __iter__(self):
        return iter(self.instructions)

    def __str__(self):
        return self.to_text()
