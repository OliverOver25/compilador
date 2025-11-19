# parser.py
import ply.yacc as yacc
from dataclasses import dataclass
from typing import List, Any
from lexer import tokens

@dataclass
class Program:
    instrs: List[Any]

# Grammar: produce instructions where each instruction is a tuple
# ("PAPER", value, lineno), ("PEN", value, lineno), ("LINE", x1,y1,x2,y2, lineno)

def p_program(p):
    "program : instructions"
    p[0] = Program(p[1])

def p_instructions_multi(p):
    "instructions : instructions instruction"
    p[0] = p[1] + [p[2]]

def p_instructions_single(p):
    "instructions : instruction"
    p[0] = [p[1]]

def p_instruction_paper(p):
    "instruction : PAPER NUMBER NEWLINE"
    lineno = p.lineno(1)
    p[0] = ("PAPER", p[2], lineno)

def p_instruction_pen(p):
    "instruction : PEN NUMBER NEWLINE"
    lineno = p.lineno(1)
    p[0] = ("PEN", p[2], lineno)

def p_instruction_line(p):
    "instruction : LINE NUMBER NUMBER NUMBER NUMBER NEWLINE"
    lineno = p.lineno(1)
    p[0] = ("LINE", p[2], p[3], p[4], p[5], lineno)

# Accept EOF versions (no trailing NEWLINE)
def p_instruction_paper_eof(p):
    "instruction : PAPER NUMBER"
    lineno = p.lineno(1)
    p[0] = ("PAPER", p[2], lineno)

def p_instruction_pen_eof(p):
    "instruction : PEN NUMBER"
    lineno = p.lineno(1)
    p[0] = ("PEN", p[2], lineno)

def p_instruction_line_eof(p):
    "instruction : LINE NUMBER NUMBER NUMBER NUMBER"
    lineno = p.lineno(1)
    p[0] = ("LINE", p[2], p[3], p[4], p[5], lineno)

def p_error(p):
    if p:
        raise SyntaxError(f"[SYNTAX ERROR] Unexpected token '{p.value}' (type={p.type}) at line {p.lineno}")
    else:
        raise SyntaxError("[SYNTAX ERROR] Unexpected end of input")

def build_parser():
    return yacc.yacc()
