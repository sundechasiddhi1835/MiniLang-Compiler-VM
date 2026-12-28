from src.lexer import tokenize, LexicalError

test_cases = {

    "Floating Point": 'LET price = 25.50;',

    "String": 'PRINT "Hello MiniLang";',

    "Comparison": 'IF x >= 100 { PRINT x; }',

    "Comments": '// This is a comment\nPRINT 50;',

    "Logical Operators": 'IF x > 10 AND y < 20 { PRINT x; }'

}

print("MINILANG ADVANCED LEXER TESTS")
print("=" * 40)

for test_name, source in test_cases.items():

    print("\nTEST:", test_name)

    try:

        tokens = tokenize(source)

        for token in tokens:
            print(token)

        print("STATUS: PASSED")

    except LexicalError as error:

        print("STATUS: FAILED")
        print(error)


print("\nINVALID CHARACTER TEST")

try:

    tokenize("LET x = @10;")

    print("STATUS: FAILED")

except LexicalError as error:

    print("STATUS: PASSED")
    print("Detected:", error)


print("\nALL TESTS COMPLETED")