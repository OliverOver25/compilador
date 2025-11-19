# lexer.py
import ply.lex as lex

tokens = (
    'PAPER', 'PEN', 'LINE',
    'NUMBER', 'NEWLINE'
)

t_ignore = " \t"

def t_PAPER(t):
    r'[Pp][Aa][Pp][Ee][Rr]'
    t.type = 'PAPER'
    return t

def t_PEN(t):
    r'[Pp][Ee][Nn]'
    t.type = 'PEN'
    return t

def t_LINE(t):
    r'[Ll][Ii][Nn][Ee]'
    t.type = 'LINE'
    return t

def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_NEWLINE(t):
    r'\n+'
    t.type = 'NEWLINE'
    t.lexer.lineno += t.value.count("\n")
    return t

def t_error(t):
    # Print and skip the illegal char
    print(f"[LEX ERROR] Illegal character {t.value[0]!r} at line {t.lexer.lineno}")
    t.lexer.skip(1)

def build_lexer():
    # ensure starting lineno = 1
    return lex.lex()
