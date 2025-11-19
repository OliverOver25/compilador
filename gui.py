# gui.py
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import re
import os

from lexer import build_lexer
from parser import build_parser

from semantic import analyze_semantics
from ir_generator import generate_ir
from translator import ir_to_svg

lexer = build_lexer()
parser = build_parser()

HIGHLIGHT_DELAY_MS = 200

class SBNGui:
    def __init__(self, root):
        self.root = root
        self.root.title("SBN Compiler")
        self.root.geometry("1200x740")

        # top frames
        top = ttk.Frame(self.root)
        top.pack(side=tk.TOP, fill=tk.BOTH, expand=False)

        left_frame = ttk.Frame(top)
        left_frame.pack(side=tk.LEFT, padx=8, pady=8)
        ttk.Label(left_frame, text="Preview").pack(anchor="w")
        self.canvas = tk.Canvas(left_frame, width=360, height=360, bg="black", highlightthickness=1, highlightbackground="gray")
        self.canvas.pack()

        center_frame = ttk.Frame(top)
        center_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=8, pady=8, expand=True)
        ttk.Label(center_frame, text="Code SBN").pack(anchor="w")
        self.code_box = scrolledtext.ScrolledText(center_frame, width=60, height=20, wrap=tk.NONE, undo=True)
        self.code_box.pack(fill=tk.BOTH, expand=True)
        # add horizontal scrollbar
        xscroll = ttk.Scrollbar(center_frame, orient=tk.HORIZONTAL, command=self.code_box.xview)
        self.code_box.configure(xscrollcommand=xscroll.set)
        xscroll.pack(fill=tk.X)

        right_frame = ttk.Frame(top)
        right_frame.pack(side=tk.LEFT, padx=8, pady=8)
        ttk.Label(right_frame, text="Generated SVG (preview)").pack(anchor="w")
        self.svg_box = scrolledtext.ScrolledText(right_frame, width=40, height=20)
        self.svg_box.pack()

        # Buttons
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill=tk.X, padx=10, pady=6)
        ttk.Button(btn_frame, text="Compilar", command=self.compile).pack(side=tk.LEFT, padx=6)
        ttk.Button(btn_frame, text="Limpiar", command=self.clear_all).pack(side=tk.LEFT, padx=6)
        ttk.Button(btn_frame, text="Cargar demo", command=self.load_demo).pack(side=tk.LEFT, padx=6)
        ttk.Button(btn_frame, text="Guardar SVG", command=self.save_svg).pack(side=tk.LEFT, padx=6)

        # Bottom tabs
        bottom = ttk.Frame(self.root)
        bottom.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=8, pady=8)
        tabs = ttk.Notebook(bottom)
        tabs.pack(fill=tk.BOTH, expand=True)

        self.tokens_box = scrolledtext.ScrolledText(tabs, height=10)
        tabs.add(self.tokens_box, text="Tokens")

        self.ast_box = scrolledtext.ScrolledText(tabs, height=10)
        tabs.add(self.ast_box, text="AST")

        self.semantics_box = scrolledtext.ScrolledText(tabs, height=10)
        tabs.add(self.semantics_box, text="Semántica / Errores")

        self.symbols_box = scrolledtext.ScrolledText(tabs, height=10)
        tabs.add(self.symbols_box, text="Tabla de Símbolos")

        self.ir_box = scrolledtext.ScrolledText(tabs, height=10)
        tabs.add(self.ir_box, text="Código Intermedio (IR)")

        self.generated_box = scrolledtext.ScrolledText(tabs, height=10)
        tabs.add(self.generated_box, text="Código Generado (SVG)")

        # Syntax highlighting tags
        self.code_box.tag_configure("kw", foreground="#2563eb")       # keywords Paper, Pen, Line -> blue
        self.code_box.tag_configure("num", foreground="#d97706")      # numbers -> orange
        self.code_box.tag_configure("errorline", background="#3b0b0b") # error line -> dark red bg
        self.code_box.tag_configure("errortext", underline=True, foreground="#ef4444")

        # schedule handle for delayed highlighting
        self._highlight_job = None
        self.code_box.bind("<<Modified>>", self._on_code_modified)

        # load demo
        self.load_demo()

    # ---------- syntax highlighting ----------
    def _on_code_modified(self, event=None):
        # reset modified flag immediately to avoid infinite loop
        self.code_box.edit_modified(False)
        if self._highlight_job:
            self.root.after_cancel(self._highlight_job)
        self._highlight_job = self.root.after(HIGHLIGHT_DELAY_MS, self._apply_highlight)

    def _apply_highlight(self):
        text = self.code_box.get("1.0", tk.END)
        # remove tags
        self.code_box.tag_remove("kw", "1.0", tk.END)
        self.code_box.tag_remove("num", "1.0", tk.END)
        # keywords: case-insensitive
        for m in re.finditer(r'\b(Paper|Pen|Line)\b', text, flags=re.IGNORECASE):
            start = f"1.0+{m.start()}c"
            end   = f"1.0+{m.end()}c"
            self.code_box.tag_add("kw", start, end)
        # numbers
        for m in re.finditer(r'\b\d+\b', text):
            start = f"1.0+{m.start()}c"
            end   = f"1.0+{m.end()}c"
            self.code_box.tag_add("num", start, end)

    # ---------- UI helpers ----------
    def clear_all(self):
        self.code_box.delete("1.0", tk.END)
        for b in (self.tokens_box, self.ast_box, self.semantics_box, self.symbols_box, self.ir_box, self.generated_box, self.svg_box):
            b.delete("1.0", tk.END)
        self.canvas.delete("all")
        self.canvas.config(bg="black")

    def load_demo(self):
        demo = """Paper 100
Pen 0
Line 50 77 22 27
Line 22 27 78 27
Line 78 27 50 77
"""
        self.code_box.delete("1.0", tk.END)
        self.code_box.insert(tk.END, demo)
        # apply highlight initially
        self._apply_highlight()

    # ---------- compile pipeline ----------
    def compile(self):
        code = self.code_box.get("1.0", tk.END)
        if not code.strip():
            messagebox.showwarning("Atención", "Escribe código SBN antes de compilar.")
            return

        # Lexing: show tokens
        try:
            lexer.input(code)
            toks = []
            while True:
                tok = lexer.token()
                if not tok:
                    break
                # token.value may be int for NUMBER, show lineno too
                val = getattr(tok, 'value', '')
                toks.append(f"{tok.type} (line {tok.lineno}): {val}")
            self.tokens_box.delete("1.0", tk.END)
            self.tokens_box.insert(tk.END, "\n".join(toks))
        except Exception as e:
            self.tokens_box.delete("1.0", tk.END)
            self.tokens_box.insert(tk.END, f"Lexer error: {e}")

        # Parsing
        try:
            program = parser.parse(code, lexer=lexer)
            self.ast_box.delete("1.0", tk.END)
            self.ast_box.insert(tk.END, repr(program))
        except Exception as e:
            self.ast_box.delete("1.0", tk.END)
            self.ast_box.insert(tk.END, f"Parse error: {e}")
            # highlight error line if possible
            m = re.search(r'line (\d+)', str(e))
            if m:
                lineno = int(m.group(1))
                self._highlight_error_line(lineno, str(e))
            return

        # Semantic analysis (advanced)
        errors, symbols = analyze_semantics(program)
        self.semantics_box.delete("1.0", tk.END)
        if errors:
            self.semantics_box.insert(tk.END, "\n".join(errors))
            # highlight all error lines
            self._clear_error_highlight()
            for e in errors:
                m = re.search(r'Line (\d+)', e)
                if m:
                    lineno = int(m.group(1))
                    self._highlight_error_line(lineno, e)
        else:
            self.semantics_box.insert(tk.END, "No semantic errors detected.")
            self._clear_error_highlight()

        # Symbol table display
        self.symbols_box.delete("1.0", tk.END)
        for k,v in symbols.items():
            self.symbols_box.insert(tk.END, f"{k} : {v}\n")

        # IR generation
        ir = generate_ir(program)
        self.ir_box.delete("1.0", tk.END)
        for inst in ir:
            self.ir_box.insert(tk.END, f"{inst}\n")

        # Translate to SVG and show generated code
        filename, svg_text = ir_to_svg(ir)
        self.generated_box.delete("1.0", tk.END)
        self.generated_box.insert(tk.END, svg_text)
        self.svg_box.delete("1.0", tk.END)
        self.svg_box.insert(tk.END, svg_text)

        # Render on canvas
        self.render_canvas(ir, symbols)
        messagebox.showinfo("Compilación", f"Compilación finalizada. SVG guardado como {filename}")

    def save_svg(self):
        text = self.svg_box.get("1.0", tk.END)
        if not text.strip():
            messagebox.showwarning("Atención", "No hay SVG para guardar. Compila primero.")
            return
        with open("output.svg", "w", encoding="utf-8") as f:
            f.write(text)
        messagebox.showinfo("Guardado", "SVG guardado como output.svg")

    # ---------- canvas rendering ----------
    def render_canvas(self, ir, symbols):
        paper = symbols.get("paper", {}).get("value", 100) if symbols.get("paper") else 100
        self.canvas.delete("all")
        self.canvas.config(bg="black")
        scale = 360 / max(1, paper)

        current_pen = 255
        for op in ir:
            if op[0] == "SET_PEN":
                current_pen = op[1]
            elif op[0] == "DRAW_LINE":
                _, x1,y1,x2,y2 = op
                mx1 = x1 * scale
                my1 = 360 - (y1 * scale)
                mx2 = x2 * scale
                my2 = 360 - (y2 * scale)
                color = f'#{current_pen:02x}{current_pen:02x}{current_pen:02x}'
                if current_pen == 0:
                    color = "white"
                self.canvas.create_line(mx1, my1, mx2, my2, fill=color, width=3, capstyle='round')

    # ---------- error highlighting helpers ----------
    def _highlight_error_line(self, lineno, errmsg=None):
        # lineno is 1-based; compute start index
        start = f"{lineno}.0"
        end = f"{lineno}.end"
        # add background tag
        self.code_box.tag_add("errorline", start, end)
        if errmsg:
            # also add inline red underline tag for that line
            self.code_box.tag_add("errortext", start, end)

    def _clear_error_highlight(self):
        self.code_box.tag_remove("errorline", "1.0", tk.END)
        self.code_box.tag_remove("errortext", "1.0", tk.END)

def run_gui():
    root = tk.Tk()
    app = SBNGui(root)
    root.mainloop()
