# Redax Programming Language

## Group Members
- Jo-Anna Martinez — 2305804
- Tashana Henry — 1804274
- Justin Mais — 2103928
- Keston Cole — 2210260
- Alva Watson — 2202985

---

## Overview

Redax is a general-purpose, high-level programming language designed and
implemented for CIT4004: Analysis of Programming Languages at the
University of Technology, Jamaica. It demonstrates the fundamental phases
of language processing: lexical analysis, syntax analysis, semantic
analysis, and interpretation.

Redax is implemented in Python 3 using PLY (Python Lex-Yacc). It provides
a simple, readable syntax for exploring core programming language
concepts: variables, arithmetic with correct precedence, control flow,
exception handling, functions, classes, and closures.

The project includes:
- A deterministic interpreter (`redax_lexer.py`, `parser.py`, `interpreter.py`)
- A command-line REPL and file runner (`main.py`)

---

## Programming Paradigm

Redax is a **multi-paradigm language**. Its primary influence is the
**procedural/imperative** paradigm — programs are ordered sequences of
statements that progressively modify variable state. It also supports
**object-oriented programming** (classes, inheritance) and **functional
programming** (first-class functions, lambda expressions, closures).

**Imperative example:**
```
let A = 10
let B = 20
let C = A + B
display C
```

**Object-oriented example:**
```
class Animal
    func speak()
        display "..."
    end
end

class Dog extends Animal
    func speak()
        display "Woof!"
    end
end
```

**Functional example:**
```
let double = lambda x -> x * 2
display double(5)
```

---

## Language Type

Redax is:
- A **general-purpose** programming language — not tied to one domain
  (unlike SQL or CSS), capable of expressing algorithms, data structures,
  and object-oriented designs across a wide range of problems.
- A **high-level** language — it abstracts away hardware-level concerns,
  using dynamic typing and automatic memory management rather than
  pointers or manual memory handling. Because it runs on the Python
  runtime, it is platform-independent.

---

## Language Features

- Variables and constants (`let`)
- Arithmetic with correct operator precedence (PEMDAS/BODMAS): `+ - * / % ^`
- Conditional statements (`if` / `else` / `end`)
- `while` loops and inclusive `for i = start to end` loops
- User-defined functions, including recursion
- Classes and single inheritance (`extends`)
- Lambda expressions and closures
- Exception handling (`try` / `catch` / `end`)
- Output statements (`display` / `print`)
- String literals with escape sequences
- Collections: lists, dictionaries, tuples
- Built-in functions: `len`, `type`, `int`, `float`, `str`, `range`, `enumerate`
- Logical operators: `and`, `or`, `not`
- Comparison operators: `== != < > <= >=`
- Membership testing: `in`
- Compound assignment: `+=`, `-=`
- Single-line comments (`--`) and multi-line comments (`/* */`)

---

## Required Sample Program

```
-- Sample program
let A = 20
let B = 40
let C = A + B * B

try
let D = C / 0
catch
display "Error: Division by zero attempted but not allowed."
end
display "The result is " C
```

**Output:**
```
Error: Division by zero attempted but not allowed.
The result is 1620
```

---

## Syntax Design

Unlike languages such as C or Java that use `{}` to delimit blocks, Redax
closes every block with the single keyword `end` — avoiding the "matched
brace" problem entirely.

```
if x > 5
    display "greater"
else
    display "smaller"
end

for i = 1 to 5
    display i
end

func greet(name)
    display "Hello " name
end
```

---

## Complete Token List

Redax defines **64 tokens** across three categories.

**Keywords (35):**
```
LET, DISPLAY, PRINT, IF, ELSE, END, WHILE, DO, FOR, TO, FUNC,
LAMBDA, RETURN, TRY, CATCH, TRUE, FALSE, AND, OR, NOT, IN,
BREAK, CONTINUE, CLASS, EXTENDS, NEW, NULL, PASS, RANGE, LEN,
TYPE, ENUMERATE, INT, FLOAT, STR
```
(`DO` is reserved for potential future use and is not currently tied to
any grammar rule.)

**Operators and Punctuation (26):**
```
PLUS, MINUS, TIMES, DIVIDE, MOD, POWER, EQUALS, PLUSEQ,
MINUSEQ, EQ, NE, LT, GT, LE, GE, LPAREN, RPAREN, LBRACK,
RBRACK, LBRACE, RBRACE, COMMA, DOT, COLON, ARROW, SEMICOLON
```

**Literals (3):**
```
NUMBER, STRING, IDENTIFIER
```

---

## Lexical Rules (Regular Expressions)

| Token | Regular Expression |
|---|---|
| IDENTIFIER | `[a-zA-Z_][a-zA-Z0-9_]*` |
| NUMBER | `\d+(\.\d+)?` |
| STRING | `"(?:\\.\|[^"\\])*"` |
| PLUS | `\+` |
| MINUS | `-` |
| TIMES | `\*` |
| DIVIDE | `/` |
| MOD | `%` |
| POWER | `\^` |
| EQUALS | `=` |
| PLUSEQ | `\+=` |
| MINUSEQ | `-=` |
| EQ | `==` |
| NE | `!=` |
| LE | `<=` |
| GE | `>=` |
| LT | `<` |
| GT | `>` |
| ARROW | `->` |
| Single-line comment | `--[^\n]*` |
| Multi-line comment | `/\*(.\|\n)*?\*/` |

---

## Grammar (BNF)

A condensed view of the grammar — see the full BNF in the project report
for every production rule.

```
<program>       ::= <statements> | ε
<statements>    ::= <statements> <statement> | <statement>
<statement>     ::= <var_decl> | <assignment> | <display_stmt>
                  | <if_stmt> | <while_stmt> | <for_stmt>
                  | <func_def> | <class_def> | <func_call>
                  | <return_stmt> | <try_stmt> | <break_stmt>
                  | <continue_stmt> | <pass_stmt> | ε

<var_decl>      ::= "let" IDENTIFIER "=" <expression>
<assignment>    ::= IDENTIFIER "=" <expression>
                  | IDENTIFIER "+=" <expression>
                  | IDENTIFIER "-=" <expression>

<display_stmt>  ::= "display" <display_args>
<display_args>  ::= <display_args> <expression> | <expression>

<if_stmt>       ::= "if" <expression> <statements> "end"
                  | "if" <expression> <statements> "else" <statements> "end"

<while_stmt>    ::= "while" <expression> <statements> "end"
<for_stmt>      ::= "for" IDENTIFIER "=" <expression> "to" <expression> <statements> "end"

<func_def>      ::= "func" IDENTIFIER "(" <param_list> ")" <statements> "end"
<class_def>     ::= "class" IDENTIFIER <statements> "end"
                  | "class" IDENTIFIER "extends" IDENTIFIER <statements> "end"

<try_stmt>      ::= "try" <statements> "catch" <statements> "end"

<expression>    ::= <expression> "+" <expression>
                  | <expression> "-" <expression>
                  | <expression> "*" <expression>
                  | <expression> "/" <expression>
                  | <expression> "%" <expression>
                  | <expression> "^" <expression>
                  | "(" <expression> ")"
                  | NUMBER | STRING | IDENTIFIER
                  | "true" | "false" | "null"
```

---

## Scope and Binding

Redax uses **lexical (static) scope** implemented through a chain of
`Environment` objects.

- `let` always creates a new binding in the **current scope** via `define_var()`
- Bare assignment (`x = value`) uses `set_var()`, which walks up the scope
  chain to update an existing variable — it raises a `RedaxNameError`
  rather than silently creating a new one if the variable was never declared
- Each function call, and each `if`/`while`/`for`/`try` block, creates its
  own child `Environment`
- Lambda expressions capture the enclosing scope at creation time (closures)

```
let x = 100

func test()
    let x = 999   -- shadows global x, does not modify it
    display x     -- prints 999
end

test()
display x         -- prints 100
```

---

## Interpreter Architecture

Redax follows the standard language-processing pipeline:

```
Source Code
     |
     v
Lexical Analyzer (redax_lexer.py)  — tokenizes source using PLY lex
     |
     v
Parser (parser.py)                 — builds AST using PLY yacc (LALR(1))
     |
     v
Abstract Syntax Tree (nested tuples)
     |
     v
Interpreter (interpreter.py)       — walks AST, performs semantic analysis
     |
     v
Program Output
```

---

## Error Handling

Redax implements error handling at three levels:

- **Lexical** — `t_error()` in `redax_lexer.py` reports illegal characters with a line number
- **Syntax** — `p_error()` in `parser.py` raises `RedaxSyntaxError` with the offending token and line number
- **Runtime** — the `RedaxError` hierarchy in `interpreter.py` (`RedaxNameError`, `RedaxTypeError`, `RedaxZeroDivisionError`, `RedaxIndexError`) is raised for undefined variables, division by zero, type mismatches, and undeclared assignment targets

```
try
let D = C / 0
catch
display "Error: Division by zero attempted but not allowed."
end
```

---

## Setup

```bash
pip install -r requirements.txt
```

This installs `ply`, the only dependency. If `pip` isn't recognized on
Windows, try `python -m pip install -r requirements.txt`.

---

## Running the Language

**Run a script file:**
```
python main.py sample.rdx
```

**Interactive REPL mode:**
```
python main.py
```

```
Redax> let x = 10
Redax> display x
10
Redax> exit
```

### REPL commands
| Command | Effect |
|---|---|
| `help` | Show a quick language reference |
| `vars` | List all currently defined variables |
| `clear` | Reset the environment (clears all variables) |
| `exit` / `quit` | Leave the console |

---

## Common Errors

| Message prefix | Meaning | Example cause |
|---|---|---|
| `Lexical Error: ...` | A character the lexer doesn't recognize | Using a symbol like `@` or `$` |
| `Syntax Error: ...` | Tokens don't form a valid statement/expression | Missing an `end`, mismatched parentheses |
| `Runtime Error: ...` | The program parsed fine but failed while running | Division by zero outside `try`/`catch`, using an undeclared variable |

Runtime errors can be caught and handled gracefully with `try`/`catch`,
as shown above.

---

## Design Notes

- **Restricted aliasing:** `let` always creates a new binding in the
  current scope and cannot alias a variable in a parent scope. Bare
  assignment can only modify a variable that was already declared with
  `let` somewhere in the scope chain — this prevents typos from silently
  creating new variables.
- **Display formatting:** `display` concatenates its arguments with no
  automatic spacing — if you want a space between two displayed values,
  include it inside your string literal (e.g. `"The result is "` has a
  trailing space).
- Class methods can refer to their own instance using either `self` or
  `this` — both are bound automatically inside method bodies.

---

## Technologies Used

| Tool | Purpose |
|---|---|
| Python 3 | Implementation language |
| PLY (Python Lex-Yacc) | Lexer and LALR(1) parser generation |
| Github | Repository hosting|

---

## Project Structure

```
Redax/
│
├── redax_lexer.py    — Lexical analyzer (PLY lex)
├── parser.py          — Syntax analyzer and AST builder (PLY yacc)
├── interpreter.py     — Semantic analyzer and tree-walking interpreter
├── main.py            — CLI entry point and REPL
├── requirements.txt   — Dependencies (ply)
├── sample.rdx         — Required sample program
├── test1.rdx          — Minimal smoke-test program
├── demo.rdx           — Feature demonstration program
└── README.md          — This file
```

---

## GitHub and Cloud Deployment

- **GitHub Repository:**https://github.com/Tashana629/Redax-.git

## Educational Purpose

Redax was built to demonstrate the major phases of programming language
implementation:

- Lexical analysis and tokenization
- Syntax analysis and parse tree / AST generation
- Semantic analysis and scope management
- Tree-walking interpretation and execution
- Exception handling at all three levels (lexical, syntax, runtime)
