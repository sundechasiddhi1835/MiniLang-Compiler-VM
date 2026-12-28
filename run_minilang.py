
"""
MiniLang Command-Line Runner
Version: 1.0

Usage:
python run_minilang.py examples\\hello.min
"""

import sys

from src.compiler import run_source


def main():

    if len(sys.argv) != 2:
        print("MiniLang Compiler and Virtual Machine")
        print("Usage: python run_minilang.py <source_file>")
        return 1

    source_path = sys.argv[1]

    try:
        with open(source_path, "r", encoding="utf-8") as source_file:
            source_code = source_file.read()

        print("MINILANG PROGRAM OUTPUT")
        print("-" * 35)

        run_source(source_code)

        print("-" * 35)
        print("Execution completed successfully.")

        return 0

    except Exception as error:
        print("ERROR:", error)
        return 1


if __name__ == "__main__":
    sys.exit(main())
