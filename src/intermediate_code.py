
"""
MiniLang Intermediate Code Representation
Version: 1.2
"""


class Instruction:
    """Represents one intermediate code instruction."""

    def __init__(self, operation, result=None, arg1=None, arg2=None):
        self.operation = operation
        self.result = result
        self.arg1 = arg1
        self.arg2 = arg2

    def __str__(self):
        op = self.operation

        if op == "ASSIGN":
            return "{} = {}".format(self.result, self.arg1)

        if op == "BINARY":
            return "{} = {} {} {}".format(
                self.result, self.arg1, self.arg2[0], self.arg2[1]
            )

        if op == "UNARY":
            return "{} = {}{}".format(
                self.result, self.arg2, self.arg1
            )

        if op == "PRINT":
            return "PRINT {}".format(self.arg1)

        if op == "LABEL":
            return "{}:".format(self.result)

        if op == "GOTO":
            return "GOTO {}".format(self.result)

        if op == "IF_FALSE":
            return "IF_FALSE {} GOTO {}".format(
                self.arg1, self.result
            )

        if op == "IF_TRUE":
            return "IF_TRUE {} GOTO {}".format(
                self.arg1, self.result
            )

        if op == "RETURN":
            return "RETURN {}".format(self.arg1)

        raise ValueError(
            "Unknown intermediate instruction: {}".format(op)
        )


class IntermediateProgram:
    """Contains the complete intermediate instruction sequence."""

    def __init__(self):
        self.instructions = []

    def add(self, instruction):
        self.instructions.append(instruction)
        return instruction

    def extend(self, instructions):
        self.instructions.extend(instructions)

    def to_list(self):
        return [str(instruction) for instruction in self.instructions]

    def to_text(self):
        return "\n".join(self.to_list())

    def __len__(self):
        return len(self.instructions)

    def __iter__(self):
        return iter(self.instructions)

    def __str__(self):
        return self.to_text()
