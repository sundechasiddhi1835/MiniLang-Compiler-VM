
from src.lexer import tokenize
from src.parser import parse, ParseError


test_cases = {

    "Variable Declaration":
    "LET x = 10;",

    "Arithmetic Expression":
    "LET result = 10 + 20 * 5;",

    "Parentheses":
    "LET result = (10 + 20) * 5;",

    "Print Statement":
    "PRINT 100;",

    "If Else Statement":
    'IF x > 10 { PRINT "Greater"; } ELSE { PRINT "Smaller"; }',

    "While Loop":
    "WHILE x < 10 { x = x + 1; }",

    "Logical Expression":
    "IF x > 10 AND y < 20 { PRINT x; }"

}


print("MINILANG PARSER TEST SUITE")
print("=" * 45)

passed = 0
failed = 0

for test_name, source in test_cases.items():

    print("\nTEST:", test_name)

    try:

        tokens = tokenize(source)

        ast = parse(tokens)

        print("AST Node:", type(ast).__name__)
        print("Statements:", len(ast.statements))
        print("STATUS: PASSED")

        passed += 1

    except Exception as error:

        print("STATUS: FAILED")
        print("ERROR:", error)

        failed += 1


print("\nINVALID SYNTAX TEST")

try:

    tokens = tokenize("LET x = 10")

    parse(tokens)

    print("STATUS: FAILED")
    failed += 1

except ParseError as error:

    print("STATUS: PASSED")
    print("Detected:", error)

    passed += 1


print("\n" + "=" * 45)
print("TOTAL TESTS:", passed + failed)
print("PASSED:", passed)
print("FAILED:", failed)

if failed == 0:
    print("ALL PARSER TESTS PASSED")
else:
    print("SOME TESTS FAILED")
