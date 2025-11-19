# ir_generator.py
# Build a simple intermediate representation (IR) from AST/instructions

from typing import List, Tuple, Any

def generate_ir(program):
    ir: List[Tuple] = []
    for instr in program.instrs:
        op = instr[0]
        if op == "PAPER":
            ir.append(("SET_BACKGROUND", instr[1]))
        elif op == "PEN":
            ir.append(("SET_PEN", instr[1]))
        elif op == "LINE":
            ir.append(("DRAW_LINE", instr[1], instr[2], instr[3], instr[4]))
        else:
            ir.append(("UNKNOWN",) + instr[1:])
    return ir
