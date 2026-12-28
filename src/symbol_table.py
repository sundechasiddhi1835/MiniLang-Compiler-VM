
"""
MiniLang Symbol Table
Version: 1.0

Maintains variable information and nested scopes.
"""


class SymbolTableError(Exception):
    """Raised when a symbol table operation is invalid."""
    pass


class Symbol:
    """Stores information about a declared variable."""

    def __init__(self, name, data_type):
        self.name = name
        self.data_type = data_type

    def __repr__(self):
        return "Symbol(name={!r}, data_type={!r})".format(
            self.name, self.data_type
        )


class SymbolTable:
    """Manages variable declarations across nested scopes."""

    def __init__(self):
        self.scopes = [{}]

    def enter_scope(self):
        """Create a new nested scope."""
        self.scopes.append({})

    def exit_scope(self):
        """Remove the current nested scope."""
        if len(self.scopes) <= 1:
            raise SymbolTableError(
                "Cannot remove the global scope."
            )
        self.scopes.pop()

    def define(self, name, data_type):
        """Declare a variable in the current scope."""
        current_scope = self.scopes[-1]

        if name in current_scope:
            raise SymbolTableError(
                "Variable '{}' is already declared in this scope.".format(
                    name
                )
            )

        symbol = Symbol(name, data_type)
        current_scope[name] = symbol
        return symbol

    def resolve(self, name):
        """Find a variable in the current or enclosing scopes."""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]

        return None

    def assign(self, name, data_type):
        """Check whether an assignment matches the declared type."""
        symbol = self.resolve(name)

        if symbol is None:
            raise SymbolTableError(
                "Variable '{}' has not been declared.".format(name)
            )

        if symbol.data_type == "float" and data_type == "int":
            return symbol

        if symbol.data_type != data_type:
            raise SymbolTableError(
                "Cannot assign {} to variable '{}' of type {}.".format(
                    data_type, name, symbol.data_type
                )
            )

        return symbol

    def current_scope_size(self):
        """Return the number of variables in the current scope."""
        return len(self.scopes[-1])
