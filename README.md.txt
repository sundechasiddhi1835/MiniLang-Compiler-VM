
# MiniLang Compiler and Virtual Machine

A lightweight, custom programming language implementation built using Python.

## Project Overview

MiniLang is a custom programming language developed to demonstrate the internal working of a compiler and virtual machine.

The project implements a complete compilation pipeline, from lexical analysis and syntax parsing to intermediate code generation, bytecode optimization, and execution.

It also includes compiler diagnostics, debugging, execution tracing, and compiler analysis tools.

## Key Features

- Custom programming language design
- Lexical analysis and tokenization
- Abstract Syntax Tree generation
- Syntax analysis and parsing
- Semantic analysis and symbol tables
- Three-Address Code generation
- Bytecode generation
- Bytecode optimization
- Virtual machine execution
- Execution tracing and debugging
- Memory snapshots and execution history
- Compiler diagnostics and error suggestions
- Compiler analysis and statistics
- Automated unit testing

## Technology Stack

- Python 3
- Object-Oriented Programming
- Compiler Design
- Data Structures
- Unit Testing
- Intermediate Representations
- Bytecode Execution

## Compiler Architecture

Source Code
    |
    v
Lexer
    |
    v
Parser
    |
    v
Abstract Syntax Tree
    |
    v
Semantic Analyzer
    |
    v
Intermediate Code Generator
    |
    v
Bytecode Generator
    |
    v
Bytecode Optimizer
    |
    v
Virtual Machine
    |
    v
Program Output

Additional modules provide diagnostics, debugging, execution tracing, and compiler analysis.

## MiniLang Language Features

Supported statements:

- LET: Variable declaration
- PRINT: Display output
- IF / ELSE: Conditional execution
- WHILE: Loop execution

Supported data types:

- Integer
- Float
- String
- Boolean

Supported operators:

- Arithmetic: +, -, *, /, %
- Comparison: ==, !=, >, <, >=, <=
- Logical: AND, OR, NOT

Additional language features:

- Comments using //
- Nested code blocks
- Variable assignment
- Expression precedence
- Semicolon-terminated statements

## Example Program

```text
LET x = 10;
LET y = 20;
LET total = x + y;

PRINT "MiniLang Compiler";
PRINT total;

IF (total > 20) {
    PRINT "Result is greater than 20";
} ELSE {
    PRINT "Result is 20 or less";
}

LET counter = 1;

WHILE (counter <= 3) {
    PRINT counter;
    counter = counter + 1;
}
```

## Project Structure

```text
Mini_Compiler_VM/
|
|-- examples/
|-- reports/
|-- src/
|   |-- ast_nodes.py
|   |-- lexer.py
|   |-- parser.py
|   |-- symbol_table.py
|   |-- semantic_analyzer.py
|   |-- intermediate_code.py
|   |-- code_generator.py
|   |-- bytecode.py
|   |-- bytecode_generator.py
|   |-- optimizer.py
|   |-- virtual_machine.py
|   |-- compiler.py
|   |-- diagnostics.py
|   |-- diagnostic_engine.py
|   |-- compiler_analysis.py
|
|-- run_minilang.py
|-- analyze_minilang.py
|-- LANGUAGE_SPEC.md
|-- README.md
```

## Installation

Python 3 is required.

No external Python packages are required for the core compiler.

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Enter the project directory:

```bash
cd Mini_Compiler_VM
```

## Running MiniLang

Execute the example program:

```bash
python run_minilang.py examples/hello.min
```

## Compiler Analysis

Generate a compiler analysis report:

```bash
python analyze_minilang.py examples/hello.min
```

Analysis includes:

- Token count
- AST node count
- Intermediate code instructions
- Bytecode instructions
- Optimized bytecode instructions
- Optimization statistics

## Running Tests

Run the complete automated test suite:

```bash
python -m unittest discover -v
```

The project has successfully completed a regression run of 161 tests.

## Development Highlights

This project demonstrates practical implementation of:

- Compiler front-end design
- Parsing and semantic validation
- Intermediate representations
- Bytecode execution
- Optimization techniques
- Runtime debugging
- Diagnostic reporting
- Automated software testing

## Project Status

Version: 1.0 preparation

Status: Core compiler implementation and regression testing completed.

## Author

Developed as an academic and portfolio project.
