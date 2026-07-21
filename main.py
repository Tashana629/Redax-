#Redax Language - Main Driver / User Interface
#Group Members: Jo-Anna Martinez, Tashana Henry, Justin Mais, Keston Cole, Alva Watson
#
# Ties together redax_lexer.py, parser.py, and interpreter.py into a single
# runnable program: a file runner and an interactive REPL.

import sys
import os
from parser import parser, lexer, RedaxSyntaxError
from interpreter import Interpreter, RedaxError
from redax_lexer import build_lexer

LANGUAGE_NAME = "Redax"
VERSION = "1.0.0"


def print_banner():
    print(f"\n{'=' * 60}")
    print(f"{LANGUAGE_NAME} v{VERSION} — Interactive Console")
    print(f"{'=' * 60}")
    print("Type Redax code and press Enter.")
    print("Commands: 'help', 'vars', 'clear', 'exit'/'quit'\n")


def print_help():
    print(f"""
{LANGUAGE_NAME} quick reference:
  Variables     : let x = 10
  Arithmetic    : + - * / % ^
  Comparisons   : < > <= >= == !=
  Logic         : and  or  not
  Collections   : [1, 2, 3]   {{a: 1, b: 2}}   (1, 2)
  Control flow  : if / else / end, while / end, for i = 1 to 10 / end
  Functions     : func name(params) ... end
  Classes       : class Name [extends Parent] ... end
  Output        : display "text" value
  Comments      : -- line comment    /* block comment */
""")


def print_tokens(source):
    """Run the source through a fresh lexer instance and print every
    token it produces -- used by --debug mode to show the lexical
    analysis phase on its own, separate from parsing/execution."""
    debug_lexer = build_lexer()   # separate instance so we don't disturb
    debug_lexer.input(source)     # the lexer parser.py actually parses with
    print("=== TOKENS ===")
    while True:
        tok = debug_lexer.token()
        if not tok:
            break
        print(f"  {tok.type:<12} {tok.value!r:<25} (line {tok.lineno})")
    print()


def format_ast(node, indent=0):
    """Recursively pretty-print the nested-tuple AST that parser.py
    builds, so it's readable when printed instead of one long tuple."""
    pad = '    ' * indent
    if isinstance(node, tuple) and node and isinstance(node[0], str):
        head = f"{pad}({node[0]}"
        rest = node[1:]
        if not rest:
            return head + ")"
        lines = [head]
        for item in rest:
            lines.append(format_ast(item, indent + 1))
        return '\n'.join(lines) + f"\n{pad})"
    elif isinstance(node, list):
        if not node:
            return f"{pad}[]"
        lines = [f"{pad}["]
        for item in node:
            lines.append(format_ast(item, indent + 1))
        lines.append(f"{pad}]")
        return '\n'.join(lines)
    elif isinstance(node, dict):
        if not node:
            return f"{pad}{{}}"
        lines = [f"{pad}{{"]
        for k, v in node.items():
            lines.append(f"{pad}    {k}:")
            lines.append(format_ast(v, indent + 2))
        lines.append(f"{pad}}}")
        return '\n'.join(lines)
    else:
        return f"{pad}{node!r}"


def print_ast(ast):
    print("=== PARSE TREE / AST ===")
    print(format_ast(ast))
    print()


def run_source(source, interpreter, debug=False):
    """Parse + execute one chunk of Redax source, printing any output it
    produces and reporting errors cleanly instead of crashing. When
    debug=True, also prints the token stream and AST before running --
    useful for demonstrating the lexical/syntax analysis phases."""
    try:
        if debug:
            print_tokens(source)

        lexer.lineno = 1  # reset so error line numbers are correct each time
        ast = parser.parse(source, lexer=lexer)
        if ast is None:
            return

        if debug:
            print_ast(ast)
            print("=== OUTPUT ===")

        interpreter._output.clear()          # only show THIS run's output
        interpreter.run(ast)
        for line in interpreter._output:
            print(line)
    except RedaxSyntaxError as e:
        print(f"Syntax Error: {e}")
    except RedaxError as e:
        print(f"Runtime Error: {e}")
    except SyntaxError as e:
        # raised by redax_lexer.py's t_error() for illegal characters
        print(f"Lexical Error: {e}")


def run_file(filename, debug=False):
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found")
        return
    with open(filename, 'r', encoding='utf-8') as f:
        source = f.read()
    print(f"Running {filename}...")
    print("-" * 60)
    interpreter = Interpreter()
    run_source(source, interpreter, debug=debug)
    print("-" * 60)


def repl(debug=False):
    print_banner()
    if debug:
        print("(debug mode: showing tokens + AST for every statement)\n")
    interpreter = Interpreter()
    buffer = ""
    prompt = f"{LANGUAGE_NAME}> "

    while True:
        try:
            line = input("... " if buffer else prompt)

            if not buffer:
                cmd = line.strip().lower()
                if cmd in ('exit', 'quit'):
                    print("Goodbye!")
                    break
                if cmd == 'help':
                    print_help()
                    continue
                if cmd == 'vars':
                    if interpreter.global_env.vars:
                        for name, value in interpreter.global_env.vars.items():
                            print(f"  {name} = {value}")
                    else:
                        print("No variables defined.")
                    continue
                if cmd == 'clear':
                    interpreter.global_env.vars.clear()
                    print("Environment cleared.")
                    continue

            buffer += line + '\n'

            # Simple heuristic: wait for balanced brackets and, for block
            # keywords, a trailing 'end' before treating input as complete.
            opens = buffer.count('(') + buffer.count('[') + buffer.count('{')
            closes = buffer.count(')') + buffer.count(']') + buffer.count('}')
            starts_block = any(
                buffer.strip().lower().startswith(kw)
                for kw in ('if ', 'while ', 'for ', 'func ', 'class ', 'try')
            )
            ends_with_end = buffer.strip().lower().endswith('end')

            if opens == closes and (not starts_block or ends_with_end) and buffer.strip():
                run_source(buffer, interpreter, debug=debug)
                buffer = ""

        except KeyboardInterrupt:
            print("\n^C - Interrupted")
            buffer = ""
        except EOFError:
            print()
            break


def main():
    args = sys.argv[1:]
    debug = '--debug' in args
    if debug:
        args = [a for a in args if a != '--debug']

    if args:
        for filename in args:
            run_file(filename, debug=debug)
    else:
        repl(debug=debug)


if __name__ == '__main__':
    main()
