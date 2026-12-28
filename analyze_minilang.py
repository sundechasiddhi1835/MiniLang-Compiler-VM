
"""
MiniLang Compiler Analysis Runner
Version: 1.0

Usage:
    python analyze_minilang.py examples\hello.min
"""

import sys
import os

from src.compiler_analysis import (
    analyze_source,
    CompilerAnalysisError
)


def main():

    if len(sys.argv) < 2:
        print("Usage: python analyze_minilang.py <source_file>")
        return 1

    source_path = sys.argv[1]

    if not os.path.isfile(source_path):
        print("Error: Source file not found: {}".format(source_path))
        return 1

    try:
        with open(source_path, "r", encoding="utf-8") as file:
            source_code = file.read()

        report = analyze_source(source_code)
        report_text = report.to_text()

        print(report_text)

        os.makedirs("reports", exist_ok=True)

        report_name = os.path.splitext(
            os.path.basename(source_path)
        )[0] + "_analysis.txt"

        report_path = os.path.join("reports", report_name)

        with open(report_path, "w", encoding="utf-8") as file:
            file.write(report_text)

        print("\nAnalysis report saved to: {}".format(report_path))

        return 0

    except (CompilerAnalysisError, OSError) as error:
        print("Analysis Error: {}".format(error))
        return 1


if __name__ == "__main__":
    sys.exit(main())
