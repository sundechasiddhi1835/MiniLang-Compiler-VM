
"""
MiniLang Compiler Analysis Runner
Version: 1.0

Runs compiler analysis and saves a text report.
"""

import os
import sys

from src.compiler_analysis import (
    analyze_source,
    CompilerAnalysisError
)


def main():

    if len(sys.argv) > 2:
        print("Usage: python run_analysis.py [source_file]")
        return 1

    if len(sys.argv) == 2:
        source_path = sys.argv[1]
    else:
        source_path = os.path.join(
            "examples", "hello.min"
        )

    if not os.path.isfile(source_path):
        print("ERROR: Source file not found:")
        print(source_path)
        return 1

    try:
        with open(
            source_path,
            "r",
            encoding="utf-8"
        ) as file:
            source_code = file.read()

        report = analyze_source(source_code)

        report_text = report.to_text()

        os.makedirs("reports", exist_ok=True)

        report_path = os.path.join(
            "reports",
            "compiler_analysis.txt"
        )

        with open(
            report_path,
            "w",
            encoding="utf-8"
        ) as file:
            file.write(report_text)

        print(report_text)

        print("\nAnalysis completed successfully.")
        print("Report saved to: {}".format(report_path))

        return 0

    except (OSError, CompilerAnalysisError) as error:
        print("ANALYSIS ERROR:")
        print(error)
        return 1


if __name__ == "__main__":
    sys.exit(main())
