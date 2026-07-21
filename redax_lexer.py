#Redax Language - Lexical Analyzer 
#Group Members: Jo-Anna Martinez, Tashana Henry, Justin Mais, Keston Cole, Alva Watson 

import ply.lex as lex 
#Reserved Words 
reserved = {
    'let': 'LET', 'display': 'DISPLAY', 'print': 'PRINT', 
    'if': 'IF', 'else': 'ELSE', 'end': 'END',
    'while': 'WHILE', 'for': 'FOR', 'to': 'TO',
    'func': 'FUNC', 'lambda': 'LAMBDA', 'return': 'RETURN',
    'try': 'TRY', 'catch': 'CATCH',
    'true': 'TRUE', 'false': 'FALSE',
    'and': 'AND', 'or': 'OR', 'not': 'NOT', 'in': 'IN',
    'break': 'BREAK', 'continue': 'CONTINUE',
    'class': 'CLASS', 'extends': 'EXTENDS', 'new': 'NEW',
    'null': 'NULL', 'pass': 'PASS',
    'range': 'RANGE', 'len': 'LEN', 'type': 'TYPE', 'enumerate': 'ENUMERATE',
    'int': 'INT', 'float': 'FLOAT', 'str': 'STR',
}
#Token List 
tokens = [
    'IDENTIFIER', 'NUMBER', 'STRING',
    'PLUS', 'MINUS', 'TIMES', 'DIVIDE', 'MOD', 'POWER',
    'EQUALS', 'PLUSEQ', 'MINUSEQ',
    'EQ', 'NE', 'LT', 'GT', 'LE', 'GE',
    'LPAREN', 'RPAREN', 'LBRACK', 'RBRACK', 'LBRACE', 'RBRACE',
    'COMMA', 'DOT', 'COLON', 'ARROW', 'SEMICOLON',
    
] + list(reserved.values())
# OPERATORS TO BE DECLARED BEFORE THEIR PREFIXES
t_ARROW = r'->' # lambda body separator, e.g. `lambda x -> x * 2`
t_PLUSEQ = r'\+=' # compound assignment: x += 1
t_MINUSEQ = r'-='# compound assignment: x -= 1
t_EQ = r'==' # equality test (must precede t_EQUALS)
t_NE = r'!=' # inequality test
t_LE = r'<=' # less-than-or-equal (must precede t_LT)
t_GE = r'>=' # greater-than-or-equal (must precede t_GT)
t_POWER = r'\^' #  exponentiation, e.g. 2 ^ 10.
t_PLUS = r'\+' # addition.  '+' is escaped because unescaped '+'; means "one or more" in regex
t_MINUS = r'-' #  subtraction / unary negation. '-' needs no escape
t_TIMES = r'\*' #  multiplication. '*' is escaped (regex "zero or more").
t_DIVIDE = r'/' # division. No escaping needed
t_MOD = r'%' # modulo (remainder).
t_EQUALS = r'=' # plain assignment, e.g. `x = 5`.
t_LT = r'<' # less than 
t_GT = r'>' # greater than 
t_LPAREN = r'\(' 
t_RPAREN = r'\)' 
t_LBRACK = r'\['
t_RBRACK = r'\]'
t_LBRACE = r'\{'
t_RBRACE = r'\}'
t_COMMA = r',' # argument / list-item separator
t_DOT = r'\.' # attribute access (obj.field).
t_COLON = r':' # dict key:value separator.
t_SEMICOLON = r';' # terminates a bare `<expression> ";"` statement.
 
t_ignore = ' \t' 

# Function- defined tokens
def t_COMMENT_LINE(t):
    r'--[^\n]*' # -- through end of line
    pass  # no return -> token is discarded, comment vanishes
 
def t_COMMENT_BLOCK(t):
    r'/\*(.|\n)*?\*/'  # /* ... */, non-greedy so it stops at first */
    t.lexer.lineno += t.value.count('\n')  # keep line count accurate
    # no return -> discarded, same as line comments
 
def t_STRING(t):
    r'"(?:\\.|[^"\\])*"' # quote, then (escaped char OR non-quote-non-backslash)*, quote
    raw = t.value[1:-1]  # strip the surrounding quotes
    t.value = bytes(raw, "utf-8").decode("unicode_escape")  # turn \n, \" etc. into real chars
    return t
 
def t_NUMBER(t):
    r'\d+(\.\d+)?'   # digits, optionally followed by a decimal point + more digits
    t.value = float(t.value) if '.' in t.value else int(t.value)  # convert text to real number now
    return t
 
def t_IDENTIFIER(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*' # letter/underscore, then letters/digits/underscores
    t.type = reserved.get(t.value.lower(), 'IDENTIFIER')  # keyword lookup, case-insensitive
    return t
 
def t_NEWLINE(t):
    r'\n+'   # one or more newlines collapse into ONE token
    t.lexer.lineno += len(t.value)  # advance the line counter for error messages

def t_error(t):
    # called when no rule matches -- fail loudly instead of skipping bad input
    raise SyntaxError(f"Lexical error at line {t.lexer.lineno}: unexpected character {t.value[0]!r}")
 
def build_lexer():
    return lex.lex()  # scans this file's t_ rules and compiles a ready-to-use lexer
