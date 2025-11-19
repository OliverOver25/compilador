# semantic.py
from typing import List, Tuple, Dict, Any

# Analyze semantics, return (errors, symbols)
# program is parser.Program

def analyze_semantics(program):
    errors: List[str] = []
    symbols: Dict[str, Dict[str, Any]] = {
        "paper": None,   # will be dict with {value, lineno}
        "pen": None      # dict with {value, lineno}
    }

    instrs = program.instrs

    paper_count = 0
    for idx, instr in enumerate(instrs, start=1):
        op = instr[0]
        if op == "PAPER":
            val = instr[1]
            lineno = instr[2]
            paper_count += 1
            if not isinstance(val, int):
                errors.append(f"[SEMANTIC ERROR] Line {lineno}: PAPER value must be integer.")
            else:
                if val <= 0:
                    errors.append(f"[SEMANTIC ERROR] Line {lineno}: PAPER must be > 0.")
                # sensible max (for scaling), warn if huge
                if val > 10000:
                    errors.append(f"[SEMANTIC WARNING] Line {lineno}: PAPER value {val} is unusually large.")
                symbols["paper"] = {"value": val, "lineno": lineno}

        elif op == "PEN":
            val = instr[1]
            lineno = instr[2]
            if not isinstance(val, int):
                errors.append(f"[SEMANTIC ERROR] Line {lineno}: PEN value must be integer.")
            else:
                # We'll treat pen as shade 0..255 (0 white in your demo => special mapping)
                if val < 0 or val > 255:
                    errors.append(f"[SEMANTIC ERROR] Line {lineno}: PEN value {val} out of range 0..255.")
                symbols["pen"] = {"value": val, "lineno": lineno}

        elif op == "LINE":
            x1,y1,x2,y2, lineno = instr[1], instr[2], instr[3], instr[4], instr[5]
            # Check that paper defined before line
            if symbols["paper"] is None:
                errors.append(f"[SEMANTIC ERROR] Line {lineno}: LINE used before PAPER declaration.")
            # coordinates must be integers and within [0 .. paper] (if paper known)
            for vpos, v in enumerate((x1,y1,x2,y2), start=1):
                if not isinstance(v, int):
                    errors.append(f"[SEMANTIC ERROR] Line {lineno}: LINE coordinate #{vpos} must be integer.")
                elif v < 0:
                    errors.append(f"[SEMANTIC ERROR] Line {lineno}: LINE coordinate {v} < 0 not allowed.")
            # if paper defined, ensure coords <= paper (semantic rule)
            if symbols["paper"]:
                pval = symbols["paper"]["value"]
                for v in (x1,y1,x2,y2):
                    if isinstance(v, int) and v > pval:
                        errors.append(f"[SEMANTIC ERROR] Line {lineno}: coordinate {v} > PAPER ({pval}).")

            # pen should be defined before drawing (warning)
            if symbols["pen"] is None:
                errors.append(f"[SEMANTIC WARNING] Line {lineno}: No PEN defined before LINE; using default.")

        else:
            # unknown instruction
            # try to find lineno if exists
            lineno = instr[-1] if len(instr) > 0 else "?"
            errors.append(f"[SEMANTIC ERROR] Line {lineno}: Unknown instruction {op}.")

    # only one PAPER allowed rule:
    if paper_count > 1:
        # find lines of PAPER declarations
        paper_lines = [instr[2] for instr in instrs if instr[0] == "PAPER"]
        errors.append(f"[SEMANTIC ERROR] Multiple PAPER declarations found on lines: {paper_lines}. Only one allowed.")

    # Build final symbol table in presentable form
    symbol_table = {}
    if symbols["paper"]:
        symbol_table["paper"] = {"value": symbols["paper"]["value"], "lineno": symbols["paper"]["lineno"]}
    else:
        symbol_table["paper"] = None
    if symbols["pen"]:
        symbol_table["pen"] = {"value": symbols["pen"]["value"], "lineno": symbols["pen"]["lineno"]}
    else:
        symbol_table["pen"] = None

    return errors, symbol_table
