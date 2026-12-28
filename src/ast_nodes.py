"""
MiniLang Abstract Syntax Tree Nodes
Version: 1.0
"""


class ASTNode:
    """Base class for all AST nodes."""
    pass


class Program(ASTNode):

    def __init__(self, statements):
        self.statements = statements


class VariableDeclaration(ASTNode):

    def __init__(self, name, value):
        self.name = name
        self.value = value


class Assignment(ASTNode):

    def __init__(self, name, value):
        self.name = name
        self.value = value


class PrintStatement(ASTNode):

    def __init__(self, expression):
        self.expression = expression


class IfStatement(ASTNode):

    def __init__(self, condition, then_branch, else_branch=None):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch


class WhileStatement(ASTNode):

    def __init__(self, condition, body):
        self.condition = condition
        self.body = body


class BinaryExpression(ASTNode):

    def __init__(self, left, operator, right):
        self.left = left
        self.operator = operator
        self.right = right


class UnaryExpression(ASTNode):

    def __init__(self, operator, operand):
        self.operator = operator
        self.operand = operand


class NumberLiteral(ASTNode):

    def __init__(self, value):
        self.value = value


class StringLiteral(ASTNode):

    def __init__(self, value):
        self.value = value


class BooleanLiteral(ASTNode):

    def __init__(self, value):
        self.value = value


class Variable(ASTNode):

    def __init__(self, name):
        self.name = name