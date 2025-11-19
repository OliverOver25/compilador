# translator.py
# Translate IR -> SVG (final target code)
from typing import List, Tuple

def ir_to_svg(ir: List[Tuple], filename="output.svg", canvas_px=500):
    # Default: map user coordinates (assumed 0..paper) to canvas_px
    paper_value = None
    for op in ir:
        if op[0] == "SET_BACKGROUND":
            paper_value = op[1]
            break
    if paper_value is None:
        paper_value = 100  # default mapping

    svg_lines = []
    svg_lines.append(f'<svg width="{canvas_px}" height="{canvas_px}" viewBox="0 0 {canvas_px} {canvas_px}" xmlns="http://www.w3.org/2000/svg">')
    # black background matches your example
    svg_lines.append(f'  <rect width="100%" height="100%" fill="black" />')

    # current pen color default white
    current_pen = 255

    scale = canvas_px / max(1, paper_value)

    for op in ir:
        if op[0] == "SET_BACKGROUND":
            # background handled above; could add gradient if needed
            pass
        elif op[0] == "SET_PEN":
            current_pen = op[1]
        elif op[0] == "DRAW_LINE":
            _, x1,y1,x2,y2 = op
            # map coords (invert y to display similar to original)
            mx1 = x1 * scale
            my1 = canvas_px - (y1 * scale)
            mx2 = x2 * scale
            my2 = canvas_px - (y2 * scale)
            stroke = f'#{current_pen:02x}{current_pen:02x}{current_pen:02x}'
            svg_lines.append(f'  <line x1="{mx1:.2f}" y1="{my1:.2f}" x2="{mx2:.2f}" y2="{my2:.2f}" stroke="{stroke}" stroke-width="3" stroke-linecap="round" />')

    svg_lines.append('</svg>')
    svg_text = "\n".join(svg_lines)

    with open(filename, "w", encoding="utf-8") as f:
        f.write(svg_text)
    return filename, svg_text
