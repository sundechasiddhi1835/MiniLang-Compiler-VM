
"""
MiniLang Lexical Analyzer
Project: Mini Compiler and Virtual Machine
Version: 1.0
"""

from dataclasses import dataclass


# --------------------------------------------------
# TOKEN DEFINITION
# --------------------------------------------------

@dataclass
class Token:
    type: str
    value: object
    line: int
    column: int

    def __repr__(self):
        return (
            f"Token({self.type}, {self.value!r}, "
            f"Line={self.line}, Column={self.column})"
        )


# --------------------------------------------------
# LEXICAL ERROR
# --------------------------------------------------

class LexicalError(Exception):
    pass


# --------------------------------------------------
# LEXER
# --------------------------------------------------

class Lexer:

    KEYWORDS = {
        "LET",
        "PRINT",
        "IF",
        "ELSE",
        "WHILE",
        "TRUE",
        "FALSE",
        "AND",
        "OR",
        "NOT"
    }

    TWO_CHARACTER_TOKENS = {
        "==": "EQUAL",
        "!=": "NOT_EQUAL",
        ">=": "GREATER_EQUAL",
        "<=": "LESS_EQUAL"
    }

    SINGLE_CHARACTER_TOKENS = {
        "+": "PLUS",
        "-": "MINUS",
        "*": "MULTIPLY",
        "/": "DIVIDE",
        "%": "MODULO",
        "=": "ASSIGN",
        ">": "GREATER",
        "<": "LESS",
        "(": "LEFT_PAREN",
        ")": "RIGHT_PAREN",
        "{": "LEFT_BRACE",
        "}": "RIGHT_BRACE",
        ";": "SEMICOLON"
    }

    def __init__(self, source_code):

        self.source = source_code
        self.position = 0
        self.line = 1
        self.column = 1

        self.tokens = []

    # ----------------------------------------------
    # CURRENT CHARACTER
    # ----------------------------------------------

    def current_char(self):

        if self.position >= len(self.source):
            return None

        return self.source[self.position]

    # ----------------------------------------------
    # NEXT CHARACTER
    # ----------------------------------------------

    def peek(self):

        next_position = self.position + 1

        if next_position >= len(self.source):
            return None

        return self.source[next_position]

    # ----------------------------------------------
    # MOVE FORWARD
    # ----------------------------------------------

    def advance(self):

        char = self.current_char()

        if char is not None:

            self.position += 1

            if char == "\n":
                self.line += 1
                self.column = 1
            else:
                self.column += 1

        return char

    # ----------------------------------------------
    # ADD TOKEN
    # ----------------------------------------------

    def add_token(self, token_type, value, line, column):

        self.tokens.append(
            Token(token_type, value, line, column)
        )

    # ----------------------------------------------
    # READ NUMBER
    # ----------------------------------------------

    def read_number(self):

        start_line = self.line
        start_column = self.column

        number = ""

        while (
            self.current_char() is not None
            and self.current_char().isdigit()
        ):

            number += self.advance()

        if (
            self.current_char() == "."
            and self.peek() is not None
            and self.peek().isdigit()
        ):

            number += self.advance()

            while (
                self.current_char() is not None
                and self.current_char().isdigit()
            ):

                number += self.advance()

            self.add_token(
                "FLOAT",
                float(number),
                start_line,
                start_column
            )

        else:

            self.add_token(
                "INTEGER",
                int(number),
                start_line,
                start_column
            )

    # ----------------------------------------------
    # READ IDENTIFIER OR KEYWORD
    # ----------------------------------------------

    def read_identifier(self):

        start_line = self.line
        start_column = self.column

        identifier = ""

        while (
            self.current_char() is not None
            and (
                self.current_char().isalnum()
                or self.current_char() == "_"
            )
        ):

            identifier += self.advance()

        if identifier in self.KEYWORDS:

            self.add_token(
                "KEYWORD",
                identifier,
                start_line,
                start_column
            )

        else:

            self.add_token(
                "IDENTIFIER",
                identifier,
                start_line,
                start_column
            )

    # ----------------------------------------------
    # READ STRING
    # ----------------------------------------------

    def read_string(self):

        start_line = self.line
        start_column = self.column

        self.advance()

        string_value = ""

        while self.current_char() is not None:

            char = self.current_char()

            if char == '"':
                self.advance()

                self.add_token(
                    "STRING",
                    string_value,
                    start_line,
                    start_column
                )

                return

            if char == "\n":

                raise LexicalError(
                    f"Unterminated string at "
                    f"line {start_line}, column {start_column}"
                )

            if char == "\\":

                self.advance()

                escaped = self.current_char()

                if escaped is None:
                    break

                escape_sequences = {
                    "n": "\n",
                    "t": "\t",
                    '"': '"',
                    "\\": "\\"
                }

                if escaped not in escape_sequences:

                    raise LexicalError(
                        f"Invalid escape sequence at "
                        f"line {self.line}, column {self.column}"
                    )

                string_value += escape_sequences[escaped]

                self.advance()

            else:

                string_value += self.advance()

        raise LexicalError(
            f"Unterminated string at "
            f"line {start_line}, column {start_column}"
        )

    # ----------------------------------------------
    # MAIN TOKENIZATION FUNCTION
    # ----------------------------------------------

    def tokenize(self):

        while self.current_char() is not None:

            char = self.current_char()

            # Ignore whitespace

            if char.isspace():

                self.advance()
                continue

            # Ignore single-line comments

            if char == "/" and self.peek() == "/":

                while (
                    self.current_char() is not None
                    and self.current_char() != "\n"
                ):

                    self.advance()

                continue

            # Numbers

            if char.isdigit():

                self.read_number()
                continue

            # Identifiers and keywords

            if char.isalpha() or char == "_":

                self.read_identifier()
                continue

            # Strings

            if char == '"':

                self.read_string()
                continue

            # Two-character operators

            two_chars = char + (self.peek() or "")

            if two_chars in self.TWO_CHARACTER_TOKENS:

                start_line = self.line
                start_column = self.column

                self.advance()
                self.advance()

                self.add_token(
                    self.TWO_CHARACTER_TOKENS[two_chars],
                    two_chars,
                    start_line,
                    start_column
                )

                continue

            # Single-character operators and symbols

            if char in self.SINGLE_CHARACTER_TOKENS:

                start_line = self.line
                start_column = self.column

                token_type = self.SINGLE_CHARACTER_TOKENS[char]

                self.advance()

                self.add_token(
                    token_type,
                    char,
                    start_line,
                    start_column
                )

                continue

            # Invalid character

            raise LexicalError(
                f"Unexpected character '{char}' "
                f"at line {self.line}, column {self.column}"
            )

        # End of file token

        self.add_token(
            "EOF",
            None,
            self.line,
            self.column
        )

        return self.tokens


# --------------------------------------------------
# CONVENIENCE FUNCTION
# --------------------------------------------------

def tokenize(source_code):

    lexer = Lexer(source_code)

    return lexer.tokenize()
