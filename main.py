import tkinter as tk
from tkinter import ttk, messagebox
import re
from lexer import Lexer
from parser_logic import Parser

# Theme Colors
BG_MAIN = "#0f172a"
BG_PANEL = "#1e293b"
BG_EDITOR = "#020617"
ACCENT = "#38bdf8"
FG_TEXT = "#f8fafc"
FG_ERROR = "#f43f5e"

class CompilerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Shalan's Compiler")
        self.root.geometry("1400x850")
        self.root.configure(bg=BG_MAIN)
        
        self.samples = {
            "Declaration Sample": "BEGIN\n  INT x := 10;\nEND",
            "If Sample": "BEGIN\n  INT x := 10;\n  IF (x > 5) THEN\n    x := x + 1;\n  ENDIF;\nEND",
            "If Else Sample": "BEGIN\n  INT x := 3;\n  IF (x > 5) THEN\n    x := x + 1;\n  ELSE\n    x := x - 1;\n  ENDIF;\nEND",
            "While Sample": "BEGIN\n  INT x := 5;\n  WHILE (x > 0) DO\n    x := x - 1;\n  ENDWHILE;\nEND",
            "Function Sample": "BEGIN\n  FUNC add(INT a, INT b) BEGIN\n    RETURN a + b;\n  END;\nEND",
            "Syntax Error Sample": "BEGIN\n  INT x := 10\nEND",
            "Lexical Error Sample": "BEGIN\n  INT x @ 10;\nEND",
            "All": "BEGIN\nFUNC test(INT limit, FLOAT rate)\nBEGIN\nSTRING name;\nINT counter;\nFLOAT total;\n\nname := Shaalan;\ncounter := 0;\ntotal := 1.5;\n\nWHILE (counter < limit) DO\nIF (counter == 3) THEN\ntotal := total + (counter * rate);\nELSE\ntotal := total + counter * 2;\nENDIF;\ncounter := counter + 1;\nENDWHILE;\n\nRETURN total;\nEND;\nEND"
        }

        self.setup_styles()
        self.setup_ui()
        self.update_cursor_pos()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        # Notebook Style
        style.configure("TNotebook", background=BG_MAIN, borderwidth=0)
        style.configure("TNotebook.Tab", background=BG_PANEL, foreground=FG_TEXT, padding=[15, 5], font=("Segoe UI", 10))
        style.map("TNotebook.Tab", background=[("selected", ACCENT)], foreground=[("selected", BG_MAIN)])
        
        # Treeview Style
        style.configure("Treeview", 
                        background=BG_PANEL, 
                        foreground=FG_TEXT, 
                        fieldbackground=BG_PANEL, 
                        borderwidth=0, 
                        font=("Segoe UI", 10),
                        rowheight=25)
        style.configure("Treeview.Heading", 
                        background=BG_MAIN, 
                        foreground=ACCENT, 
                        font=("Segoe UI", 10, "bold"),
                        borderwidth=0)
        style.map("Treeview", background=[('selected', ACCENT)], foreground=[('selected', BG_MAIN)])
        
        # Button Style
        style.configure("Accent.TButton", 
                        background=ACCENT, 
                        foreground=BG_MAIN, 
                        font=("Segoe UI", 10, "bold"),
                        padding=5)
        style.map("Accent.TButton", background=[("active", "#7dd3fc")])
        
        style.configure("Normal.TButton", 
                        background=BG_PANEL, 
                        foreground=FG_TEXT, 
                        font=("Segoe UI", 10),
                        padding=5)
        
        # Combobox Style
        style.configure("TCombobox", fieldbackground=BG_PANEL, background=BG_PANEL, foreground=FG_TEXT)

    def setup_ui(self):
        # 1. Toolbar
        toolbar = tk.Frame(self.root, bg=BG_MAIN, pady=10, padx=20)
        toolbar.pack(fill=tk.X)

        tk.Label(toolbar, text="Shalan's Compiler", bg=BG_MAIN, fg=ACCENT, font=("Segoe UI", 14, "bold")).pack(side=tk.LEFT, padx=(0, 20))
        
        self.btn_run = ttk.Button(toolbar, text="▶ START ANALYSIS", style="Accent.TButton", command=self.run_compiler)
        self.btn_run.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(toolbar, text="🧹 CLEAR", style="Normal.TButton", command=self.clear_code).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="🔄 RESET", style="Normal.TButton", command=self.reset_sample).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar, text="📋 COPY TOKENS", style="Normal.TButton", command=self.copy_tokens).pack(side=tk.LEFT, padx=5)

        # 2. Main Content (PanedWindow)
        self.main_paned = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, bg=BG_MAIN, sashwidth=4, bd=0)
        self.main_paned.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        # 2a. Left Explorer (Samples)
        self.explorer_frame = tk.Frame(self.main_paned, bg=BG_PANEL, width=200, highlightthickness=1, highlightbackground="#334155")
        self.main_paned.add(self.explorer_frame, width=200)
        
        tk.Label(self.explorer_frame, text=" EXPLORER ", bg=BG_MAIN, fg=ACCENT, font=("Segoe UI", 10, "bold"), pady=5).pack(fill=tk.X)
        
        self.sample_list = ttk.Treeview(self.explorer_frame, show="tree", selectmode="browse")
        self.sample_list.pack(fill=tk.BOTH, expand=True)
        self.sample_list.bind("<<TreeviewSelect>>", self.on_explorer_select)
        
        # Populate Explorer with categories/files
        icons = {
            "Declaration Sample": "📄",
            "If Sample": "🌿",
            "If Else Sample": "🌳",
            "While Sample": "🔄",
            "Function Sample": "⚙️",
            "Syntax Error Sample": "⚠️",
            "Lexical Error Sample": "🛑",
            "All": "🌟"
        }
        for name in self.samples.keys():
            icon = icons.get(name, "📝")
            self.sample_list.insert("", tk.END, iid=name, text=f" {icon} {name}")

        # 2b. Editor
        editor_container = tk.Frame(self.main_paned, bg=BG_EDITOR, highlightthickness=1, highlightbackground="#334155")
        self.main_paned.add(editor_container, width=600)
        
        self.line_numbers = tk.Canvas(editor_container, width=45, bg=BG_PANEL, highlightthickness=0)
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)

        sb_v = tk.Scrollbar(editor_container, orient=tk.VERTICAL, command=self.sync_scroll)
        sb_v.pack(side=tk.RIGHT, fill=tk.Y)

        self.code_input = tk.Text(editor_container, bg=BG_EDITOR, fg=FG_TEXT, 
                                  insertbackground=ACCENT, font=("Consolas", 12), 
                                  relief=tk.FLAT, undo=True, yscrollcommand=sb_v.set,
                                  padx=10, pady=10)
        self.code_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.code_input.tag_configure("error_line", background="#4c1d23") 

        self.code_input.bind('<KeyRelease>', lambda e: self.on_content_change())
        self.code_input.bind('<Button-1>', lambda e: self.root.after(1, self.update_cursor_pos))
        
        # 2c. Right Results Panel (Stacked Layout)
        right_panel = tk.Frame(self.main_paned, bg=BG_MAIN)
        self.main_paned.add(right_panel, width=650)
        
        # Configure Grid: Row 0 takes all extra space
        right_panel.grid_rowconfigure(0, weight=1) 
        right_panel.grid_rowconfigure(1, weight=0) 
        right_panel.grid_rowconfigure(2, weight=0) 
        right_panel.grid_columnconfigure(0, weight=1)
        right_panel.grid_columnconfigure(1, weight=1)

        panel_opts = {"bg": BG_PANEL, "fg": ACCENT, "font": ("Segoe UI", 9, "bold"), "bd": 0, "highlightthickness": 1, "highlightbackground": "#334155"}

        # 1. Tokens Panel (Top Left)
        tokens_frame = tk.LabelFrame(right_panel, text=" TOKENS ", **panel_opts)
        tokens_frame.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        
        self.token_table = ttk.Treeview(tokens_frame, columns=("V", "T", "L"), show="headings")
        for c, h in zip(("V", "T", "L"), ("Value", "Type", "Line")):
            self.token_table.heading(c, text=h)
            self.token_table.column(c, width=80)
        self.token_table.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.token_count_label = tk.Label(tokens_frame, text="Total Tokens: 0", bg=BG_PANEL, fg=ACCENT, font=("Segoe UI", 8, "bold"))
        self.token_count_label.pack(side=tk.BOTTOM, anchor="w", padx=5)

        # 2. Parse Tree Panel (Top Right)
        tree_frame = tk.LabelFrame(right_panel, text=" PARSE TREE ", **panel_opts)
        tree_frame.grid(row=0, column=1, sticky="nsew", padx=2, pady=2)
        
        self.parse_tree_view = ttk.Treeview(tree_frame, show="tree")
        self.parse_tree_view.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 3. Grammar Panel (Compact Horizontal Strip)
        grammar_frame = tk.LabelFrame(right_panel, text=" GRAMMAR (CFG) ", **panel_opts)
        grammar_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=2, pady=(0, 2))
        
        # Height=4 makes it a compact strip (~100px)
        self.grammar_text = tk.Text(grammar_frame, bg=BG_PANEL, fg="#a6e22e", font=("Consolas", 10), 
                                    relief=tk.FLAT, padx=5, pady=5, height=4)
        self.grammar_text.pack(fill=tk.BOTH, expand=True)
        cfg = """
Program --> BEGIN Stmt_list END
Stmt_list --> Stmt ; Stmt_list | ε
Stmt --> Decl | Assign | Cond | Loop | Method_decl | Method_call | RETURN Expr
Decl --> Type id | Type id := Expr
Type --> INT | FLOAT | STRING
Assign --> id := Expr
Cond --> IF ( Comp ) THEN Stmt_list Else_part ENDIF
Else_part --> ELSE Stmt_list | ε
Loop --> WHILE ( Comp ) DO Stmt_list ENDWHILE
Method_decl --> FUNC id ( Params ) BEGIN Stmt_list END
Params --> Type id Params_tail | ε
Params_tail --> , Type id Params_tail | ε
Method_call --> id ( Args )
Args --> Expr Args_tail | ε
Args_tail --> , Expr Args_tail | ε
Comparison --> Expr RelOp Expr
RelOp --> > | < | >= | <= | == | !=
Expr --> Term Expr'
Expr' --> + Term Expr' | - Term Expr' | ε
Term --> Factor Term'
Term' --> * Factor Term' | / Factor Term' | ε
Factor --> ( Expr ) | id | num | Method_call
        """
        self.grammar_text.insert(tk.END, cfg.strip())
        self.grammar_text.config(state=tk.DISABLED)

        # 4. Errors Panel (Compact Horizontal Strip)
        errors_frame = tk.LabelFrame(right_panel, text=" ERRORS ", **panel_opts)
        errors_frame.config(fg=FG_ERROR)
        errors_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=2, pady=(0, 2))
        
        # Height=3 keeps errors very compact
        self.error_table = ttk.Treeview(errors_frame, columns=("Type", "Line", "Message"), show="headings", height=3)
        self.error_table.heading("Type", text="Error Type")
        self.error_table.heading("Line", text="Line")
        self.error_table.heading("Message", text="Message")
        self.error_table.column("Type", width=100)
        self.error_table.column("Line", width=40)
        self.error_table.column("Message", width=400)
        self.error_table.pack(fill=tk.BOTH, expand=True, padx=5, pady=2)

        # 3. Status Bar
        self.status_bar = tk.Frame(self.root, bg=BG_PANEL, height=25)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.lbl_status = tk.Label(self.status_bar, text="Status: Ready", bg=BG_PANEL, fg=ACCENT, font=("Segoe UI", 9))
        self.lbl_status.pack(side=tk.LEFT, padx=20)
        
        self.lbl_tokens = tk.Label(self.status_bar, text="Tokens: 0", bg=BG_PANEL, fg=FG_TEXT, font=("Segoe UI", 9))
        self.lbl_tokens.pack(side=tk.LEFT, padx=20)
        
        self.lbl_cursor = tk.Label(self.status_bar, text="Line: 1 | Col: 0", bg=BG_PANEL, fg=FG_TEXT, font=("Segoe UI", 9))
        self.lbl_cursor.pack(side=tk.RIGHT, padx=20)

        # Initial content
        self.reset_sample()

    def sync_scroll(self, *args):
        self.code_input.yview(*args)
        self.redraw_line_numbers()

    def on_content_change(self): 
        self.redraw_line_numbers()
        self.update_cursor_pos()

    def update_cursor_pos(self, event=None):
        line, col = self.code_input.index(tk.INSERT).split(".")
        self.lbl_cursor.config(text=f"Line: {line} | Col: {col}")

    def redraw_line_numbers(self):
        self.line_numbers.delete("all")
        i = self.code_input.index("@0,0")
        while True:
            dline = self.code_input.dlineinfo(i)
            if dline is None: break
            y = dline[1]
            linenum = str(i).split(".")[0]
            self.line_numbers.create_text(22, y, anchor="nw", text=linenum, fill="#475569", font=("Consolas", 10))
            i = self.code_input.index("%s+1line" % i)

    def on_explorer_select(self, event):
        selected = self.sample_list.selection()
        if not selected: return
        sample_name = selected[0]
        if sample_name in self.samples:
            self.clear_code()
            self.code_input.insert("1.0", self.samples[sample_name])
            self.redraw_line_numbers()
            self.update_cursor_pos()

    def clear_code(self):
        self.code_input.delete("1.0", tk.END)
        for i in self.token_table.get_children(): self.token_table.delete(i)
        for i in self.parse_tree_view.get_children(): self.parse_tree_view.delete(i)
        for i in self.error_table.get_children(): self.error_table.delete(i)
        self.code_input.tag_remove("error_line", "1.0", tk.END)
        self.lbl_status.config(text="Status: Ready", fg=ACCENT)
        self.lbl_tokens.config(text="Tokens: 0")
        self.token_count_label.config(text="Total Tokens: 0")
        self.update_cursor_pos()

    def reset_sample(self):
        self.sample_list.selection_set("Declaration Sample")
        self.on_explorer_select(None)

    def copy_tokens(self):
        tokens_text = "VALUE\t\tTYPE\t\tLINE\n" + "-"*40 + "\n"
        for child in self.token_table.get_children():
            v, t, l = self.token_table.item(child)["values"]
            tokens_text += f"{v}\t\t{t}\t\t{l}\n"
        self.root.clipboard_clear()
        self.root.clipboard_append(tokens_text)
        messagebox.showinfo("Clipboard", "Tokens copied to clipboard!")

    def run_compiler(self):
        self.code_input.tag_remove("error_line", "1.0", tk.END)
        for i in self.token_table.get_children(): self.token_table.delete(i)
        for i in self.parse_tree_view.get_children(): self.parse_tree_view.delete(i)
        for i in self.error_table.get_children(): self.error_table.delete(i)
        
        code = self.code_input.get("1.0", "end-1c")
        if not code.strip():
            return

        try:
            lexer = Lexer(code)
            tokens = lexer.get_tokens()
            
            # Filter EOF for display
            display_tokens = [t for t in tokens if t.type != 'EOF']
            for t in display_tokens: 
                self.token_table.insert("", tk.END, values=(t.value, t.type, t.line))
            
            self.lbl_tokens.config(text=f"Tokens: {len(display_tokens)}")
            self.token_count_label.config(text=f"Total Tokens: {len(display_tokens)}")

            parser = Parser(tokens)
            syntax_tree = parser.parse_program()
            self.display_tree("", syntax_tree)
            
            self.lbl_status.config(text="Status: Success", fg="#10b981") # Green
            messagebox.showinfo("Success", "Analysis Completed Successfully!")

        except Exception as e:
            error_msg = str(e)
            error_type = "Unknown Error"
            if "Lexical Error" in error_msg: error_type = "Lexical Error"
            elif "Syntax Error" in error_msg: error_type = "Syntax Error"
            
            line = "N/A"
            m = re.search(r"line (\d+)", error_msg)
            if m:
                line = m.group(1)
                self.code_input.tag_add("error_line", f"{line}.0", f"{line}.end")
                self.code_input.see(f"{line}.0")
            
            self.error_table.insert("", tk.END, values=(error_type, line, error_msg))
            self.lbl_status.config(text="Status: Error", fg=FG_ERROR)
            messagebox.showerror("Error", error_msg)

    def display_tree(self, p, n):
        i = self.parse_tree_view.insert(p, tk.END, text=n.name, open=True)
        for c in n.children:
            if hasattr(c, 'children'): 
                self.display_tree(i, c)
            else: 
                self.parse_tree_view.insert(i, tk.END, text=str(c))

if __name__ == "__main__":
    root = tk.Tk()
    app = CompilerGUI(root)
    root.mainloop()
