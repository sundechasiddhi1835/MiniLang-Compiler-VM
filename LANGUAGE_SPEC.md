
# MiniLang - Programming Language Specification

Version: 1.0

## 1. Introduction

MiniLang is a custom programming language developed as part of the Mini Compiler and Virtual Machine project.

It is designed to demonstrate compiler construction, lexical analysis, syntax analysis, semantic analysis, intermediate code generation and virtual machine execution.

## 2. Data Types

- Integer
- Floating-point number
- String
- Boolean

## 3. Keywords

- LET
- PRINT
- IF
- ELSE
- WHILE
- TRUE
- FALSE

## 4. Operators

### Arithmetic
+ Addition
- Subtraction
* Multiplication
/ Division
% Modulus

### Comparison
== Equal
!= Not equal
> Greater than
< Less than
>= Greater than or equal
<= Less than or equal

### Logical
AND
OR
NOT

### Assignment
=

## 5. Statements

### Variable declaration
LET x = 10;

### Variable assignment
x = 20;

### Output
PRINT x;

### Conditional statement
IF x > 10 {
    PRINT "Greater";
}
ELSE {
    PRINT "Smaller";
}

### Loop
WHILE x < 10 {
    x = x + 1;
}

## 6. Comments

Single-line comments begin with //.

Example:
// This is a comment

## 7. Language Rules

1. Keywords are written in uppercase.
2. Identifiers are case-sensitive.
3. Statements end with semicolons.
4. Code blocks use opening and closing braces.
5. Variables must be declared before use.
6. Variables cannot be declared more than once in the same scope.
7. Invalid syntax must produce meaningful errors.
8. Division by zero must be detected.

## 8. Compiler Architecture

Source Code
    |
    v
Lexical Analyzer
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
Virtual Machine
    |
    v
Program Output

## 9. Project Objective

To develop a functional mini compiler and stack-based virtual machine using Python without relying on an existing compiler framework.
