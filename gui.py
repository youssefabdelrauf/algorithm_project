import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageDraw, ImageOps, ImageTk

BG = "#0b132b"
HEADER_BG = "#0f1936"
CARD = "#1c2541"
CARD_ALT = "#161f3b"
BORDER = "#2a3860"
ACCENT = "#28a9e0"
ACCENT_HOVER = "#47bcf0"
ACCENT_TEXT = "#071226"
PILL_BG = "#253359"
OPT_CELL = "#1b3a63"
TEXT = "#f1f5f9"
MUTED = "#94a3b8"
ERROR = "#fb7185"
SUCCESS = "#34d399"

ASSET_MAP = {
    "Bodyweight Squat": "bodyweight_squat.jpg",
    "Forward Lunge": "forward_lunge.jpg",
    "Knee Push-Up": "knee_push_up.jpg",
    "Standard Push-Up": "standard_push_up.jpg",
    "Front Plank": "front_plank.jpg",
    "Forearm Side Plank": "forearm_side_plank.png",
}


def _rounded_mask(size, radius):
    scale = 4
    w, h = size[0] * scale, size[1] * scale
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius * scale, fill=255)
    return mask.resize(size, Image.Resampling.LANCZOS)


def _load_rounded_photo(path, size, radius, bg_hex, contain_white=False):
    if not os.path.exists(path):
        return None
    img = Image.open(path).convert("RGBA")
    if contain_white:
        pad = 6
        inner = ImageOps.contain(img, (size[0] - pad * 2, size[1] - pad * 2), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", size, (255, 255, 255, 255))
        canvas.paste(inner, ((size[0] - inner.width) // 2, (size[1] - inner.height) // 2), inner)
        img = canvas
    else:
        img = ImageOps.fit(img, size, Image.Resampling.LANCZOS)

    img.putalpha(_rounded_mask(size, radius))
    bg = Image.new("RGBA", size, bg_hex)
    bg.paste(img, (0, 0), img)
    return ImageTk.PhotoImage(bg.convert("RGB"))


class SliderBar(tk.Canvas):
    """Custom dark-navy range slider synchronized with a numeric Int/String variable."""

    def __init__(self, parent, var, max_val=180, on_change=None):
        super().__init__(parent, height=28, bg=CARD, highlightthickness=0, cursor="hand2")
        self.var = var
        self.max_val = max_val
        self.on_change = on_change
        self.value = 60
        self.bind("<Configure>", lambda _e: self.redraw())
        self.bind("<Button-1>", self._on_drag)
        self.bind("<B1-Motion>", self._on_drag)

    def set_value(self, val):
        self.value = max(0, min(self.max_val, int(val)))
        self.redraw()

    def _on_drag(self, event):
        w = max(1, self.winfo_width() - 24)
        ratio = max(0.0, min(1.0, (event.x - 12) / w))
        self.value = int(round(ratio * self.max_val))
        self.redraw()
        if self.on_change:
            self.on_change(self.value)

    def redraw(self):
        self.delete("all")
        w = self.winfo_width()
        if w < 30:
            return
        cy = 14
        x0, x1 = 12, w - 12
        ratio = self.value / self.max_val if self.max_val else 0
        xp = x0 + ratio * (x1 - x0)
        self.create_line(x0, cy, x1, cy, fill="#33436e", width=6, capstyle="round")
        if xp > x0:
            self.create_line(x0, cy, xp, cy, fill=ACCENT, width=6, capstyle="round")
        r = 9
        self.create_oval(xp - r, cy - r, xp + r, cy + r, fill=ACCENT, outline="#ffffff", width=2)


class CheckBoxIcon(tk.Canvas):
    """Crisp dark-mode checkbox widget."""

    def __init__(self, parent, checked=True, command=None):
        super().__init__(parent, width=22, height=22, bg=CARD, highlightthickness=0, cursor="hand2")
        self.checked = checked
        self.command = command
        self.bind("<Button-1>", lambda _e: self.toggle())
        self.redraw()

    def toggle(self):
        self.checked = not self.checked
        self.redraw()
        if self.command:
            self.command(self.checked)

    def redraw(self):
        self.delete("all")
        if self.checked:
            self.create_rectangle(2, 2, 20, 20, fill=ACCENT, outline=ACCENT, width=2)
            self.create_line(6, 11, 10, 15, 16, 7, fill=ACCENT_TEXT, width=2.4, capstyle="round", joinstyle="round")
        else:
            self.create_rectangle(2, 2, 20, 20, fill=CARD_ALT, outline="#4e6191", width=2)


class PhysioApp:
    def __init__(self, root, exercises, solve, benefits, fatigues):
        self.root = root
        self.exercises = exercises
        self.solve = solve
        self.benefits = benefits or [0] * len(exercises)
        self.fatigues = fatigues or [0] * len(exercises)
        self.benefit_map = dict(zip(exercises, self.benefits))
        self.fatigue_map = dict(zip(exercises, self.fatigues))

        self.assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
        self.images = {}
        self.current_budget = 60
        self.current_table = []
        self.current_selected = []
        self.current_active_exercises = list(exercises)
        self.show_all_cols = False
        self.checkboxes = []
        self.card_frames = []

        self.root.title("PhysioApp · Physiotherapy Exercise Optimizer")
        self.root.geometry("1120x740")
        self.root.minsize(960, 650)
        self.root.configure(bg=BG)

        self._setup_styles()
        self._load_assets()

        self.pages = {}
        self._build_page1()
        self._build_page2()
        self._build_page3()
        self._build_page4()

        self._center_window()
        self.show_page(1)

    def _setup_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "DP.Treeview", background=CARD, fieldbackground=CARD, foreground=TEXT,
            rowheight=34, borderwidth=0, relief="flat", font=("Segoe UI", 9),
        )
        style.configure(
            "DP.Treeview.Heading", background=CARD_ALT, foreground=ACCENT,
            relief="flat", padding=(8, 8), font=("Segoe UI", 9, "bold"),
        )
        style.map("DP.Treeview.Heading", background=[("active", "#212e52")])
        style.map("DP.Treeview", background=[("selected", "#213f6e")], foreground=[("selected", "#ffffff")])
        style.configure("Dark.Horizontal.TScrollbar", background=BORDER, troughcolor=BG, bordercolor=BG, arrowcolor=MUTED)
        style.configure("Dark.Vertical.TScrollbar", background=BORDER, troughcolor=BG, bordercolor=BG, arrowcolor=MUTED)

    def _load_assets(self):
        hero_path = os.path.join(self.assets_dir, "hero_physio.jpg")
        self.images["hero"] = _load_rounded_photo(hero_path, (540, 304), radius=12, bg_hex=CARD)
        for name, fname in ASSET_MAP.items():
            p = os.path.join(self.assets_dir, fname)
            self.images[name] = _load_rounded_photo(p, (88, 88), radius=12, bg_hex=CARD, contain_white=True)

    def _primary_btn(self, parent, text, command, padx=22, pady=9):
        btn = tk.Button(
            parent, text=text, command=command, bg=ACCENT, fg=ACCENT_TEXT,
            activebackground=ACCENT_HOVER, activeforeground=ACCENT_TEXT,
            relief="flat", cursor="hand2", font=("Segoe UI", 10, "bold"),
            padx=padx, pady=pady, bd=0,
        )
        btn.bind("<Enter>", lambda _e: btn.configure(bg=ACCENT_HOVER))
        btn.bind("<Leave>", lambda _e: btn.configure(bg=ACCENT))
        return btn

    def _outline_btn(self, parent, text, command, padx=16, pady=8):
        btn = tk.Button(
            parent, text=text, command=command, bg=CARD_ALT, fg=TEXT,
            activebackground="#243159", activeforeground=TEXT,
            relief="flat", cursor="hand2", font=("Segoe UI", 9, "bold"),
            padx=padx, pady=pady, bd=0,
            highlightbackground=BORDER, highlightthickness=1,
        )
        btn.bind("<Enter>", lambda _e: btn.configure(bg="#243159"))
        btn.bind("<Leave>", lambda _e: btn.configure(bg=CARD_ALT))
        return btn

    def _make_exercise_card(self, parent, name, benefit, fatigue, selectable=False, idx=0, badge=None):
        card = tk.Frame(
            parent, bg=CARD, highlightbackground=ACCENT if selectable else BORDER,
            highlightthickness=1, padx=14, pady=12,
        )

        cb = None
        if selectable:
            def on_toggle(checked, i=idx, c=card):
                c.configure(highlightbackground=ACCENT if checked else BORDER)
                self._update_selected_count()

            cb = CheckBoxIcon(card, checked=True, command=on_toggle)
            cb.pack(side="left", padx=(0, 12))

        photo = self.images.get(name)
        if photo:
            img_lbl = tk.Label(card, image=photo, bg=CARD, bd=0)
            img_lbl.pack(side="left", padx=(0, 14))
        else:
            ph = tk.Frame(card, width=88, height=88, bg="#ffffff")
            ph.pack(side="left", padx=(0, 14))
            ph.pack_propagate(False)
            tk.Label(ph, text="🏃", bg="#ffffff", fg=ACCENT_TEXT, font=("Segoe UI", 24)).pack(expand=True)

        info = tk.Frame(card, bg=CARD)
        info.pack(side="left", fill="both", expand=True)

        tk.Label(info, text=name, bg=CARD, fg=TEXT, font=("Segoe UI", 12, "bold"), anchor="w").pack(anchor="w", pady=(2, 6))

        pills = tk.Frame(info, bg=CARD)
        pills.pack(anchor="w")
        for txt in (f"Benefit: {benefit}", f"Fatigue: {fatigue / 10:.1f}"):
            tk.Label(
                pills, text=txt, bg=PILL_BG, fg=TEXT, font=("Segoe UI", 9),
                padx=10, pady=3, highlightbackground=BORDER, highlightthickness=1,
            ).pack(side="left", padx=(0, 8))

        if badge:
            b_row = tk.Frame(info, bg=CARD)
            b_row.pack(anchor="w", pady=(7, 0))
            tk.Label(
                b_row, text=badge, bg="#143254", fg=ACCENT,
                font=("Segoe UI", 8, "bold"), padx=9, pady=2,
                highlightbackground=ACCENT, highlightthickness=1,
            ).pack(side="left")

        return card, cb

    def show_page(self, num):
        for p in self.pages.values():
            p.pack_forget()
        self.pages[num].pack(fill="both", expand=True)

    # ---------- PAGE 1: Welcome / Start Screen ----------
    def _build_page1(self):
        page = tk.Frame(self.root, bg=BG)
        self.pages[1] = page

        top = tk.Frame(page, bg=HEADER_BG, padx=20, pady=12, highlightbackground=BORDER, highlightthickness=1)
        top.pack(fill="x")
        tk.Label(top, text="PhysioApp", bg=HEADER_BG, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(side="left")

        center = tk.Frame(page, bg=BG)
        center.pack(fill="both", expand=True)

        card = tk.Frame(
            center, bg=CARD, highlightbackground=BORDER, highlightthickness=1,
            padx=36, pady=28,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            card, text="Welcome to Physiotherapy Exercise Optimizer",
            bg=CARD, fg=TEXT, font=("Segoe UI", 17, "bold"),
        ).pack(pady=(0, 20))

        hero = self.images.get("hero")
        if hero:
            tk.Label(card, image=hero, bg=CARD, bd=0).pack(pady=(0, 22))
        else:
            box = tk.Frame(card, width=540, height=280, bg=CARD_ALT, highlightbackground=BORDER, highlightthickness=1)
            box.pack(pady=(0, 22))
            box.pack_propagate(False)
            tk.Label(box, text="🏥 Physical Therapy Rehabilitation Planner", bg=CARD_ALT, fg=ACCENT, font=("Segoe UI", 14, "bold")).pack(expand=True)

        self._primary_btn(card, "Start  ▶", lambda: self.show_page(2), padx=38, pady=11).pack()

    # ---------- PAGE 2: Available Exercises & Budget Setup ----------
    def _build_page2(self):
        page = tk.Frame(self.root, bg=BG)
        self.pages[2] = page

        hdr = tk.Frame(page, bg=HEADER_BG, padx=22, pady=12, highlightbackground=BORDER, highlightthickness=1)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Available Exercises", bg=HEADER_BG, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(side="left")
        self.sel_count_lbl = tk.Label(hdr, text="", bg=HEADER_BG, fg=ACCENT, font=("Segoe UI", 9, "bold"))
        self.sel_count_lbl.pack(side="right")

        body = tk.Frame(page, bg=BG, padx=24, pady=14)
        body.pack(fill="both", expand=True)

        top_nav = tk.Frame(body, bg=BG)
        top_nav.pack(fill="x", pady=(0, 12))
        self._outline_btn(top_nav, "← Back", lambda: self.show_page(1), padx=14, pady=6).pack(side="left")

        grid = tk.Frame(body, bg=BG)
        grid.pack(fill="both", expand=True)
        grid.columnconfigure(0, weight=1, uniform="exgrid")
        grid.columnconfigure(1, weight=1, uniform="exgrid")

        self.checkboxes = []
        self.card_frames = []
        for idx, (name, b, f) in enumerate(zip(self.exercises, self.benefits, self.fatigues)):
            card, cb = self._make_exercise_card(grid, name, b, f, selectable=True, idx=idx)
            r, c = divmod(idx, 2)
            card.grid(row=r, column=c, sticky="nsew", padx=(0 if c == 0 else 8, 8 if c == 0 else 0), pady=6)
            grid.rowconfigure(r, weight=1)
            self.checkboxes.append(cb)
            self.card_frames.append(card)

        self._update_selected_count()

        # Bottom Budget Panel
        budget_panel = tk.Frame(body, bg=CARD, highlightbackground=BORDER, highlightthickness=1, padx=18, pady=14)
        budget_panel.pack(fill="x", pady=(10, 12))

        lbl_row = tk.Frame(budget_panel, bg=CARD)
        lbl_row.pack(fill="x", pady=(0, 8))
        tk.Label(lbl_row, text="Set Budget (×10):", bg=CARD, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(side="left")
        self.budget_hint_lbl = tk.Label(lbl_row, text="Equivalent: 6.0 fatigue points", bg=CARD, fg=ACCENT, font=("Segoe UI", 9))
        self.budget_hint_lbl.pack(side="right")

        ctrl_row = tk.Frame(budget_panel, bg=CARD)
        ctrl_row.pack(fill="x")

        self.budget_var = tk.StringVar(value="60")
        self.budget_entry = tk.Entry(
            ctrl_row, textvariable=self.budget_var, width=16, bg=CARD_ALT, fg=TEXT,
            insertbackground=ACCENT, relief="flat", font=("Segoe UI", 12, "bold"),
            highlightbackground=BORDER, highlightcolor=ACCENT, highlightthickness=1,
        )
        self.budget_entry.pack(side="left", ipady=6, padx=(0, 16))

        def on_slider_move(val):
            self._syncing = True
            self.budget_var.set(str(val))
            self.budget_hint_lbl.configure(text=f"Equivalent: {val / 10:.1f} fatigue points", fg=ACCENT)
            self._syncing = False

        self._syncing = False
        self.slider = SliderBar(ctrl_row, self.budget_var, max_val=180, on_change=on_slider_move)
        self.slider.pack(side="left", fill="x", expand=True)

        def on_entry_change(*_args):
            if self._syncing:
                return
            raw = self.budget_var.get().strip()
            if raw.isdigit():
                val = int(raw)
                self.slider.set_value(val)
                self.budget_hint_lbl.configure(text=f"Equivalent: {val / 10:.1f} fatigue points", fg=ACCENT)
            else:
                self.budget_hint_lbl.configure(text="Enter a non-negative whole number", fg=ERROR)

        self.budget_var.trace_add("write", on_entry_change)
        self.budget_entry.bind("<Return>", lambda _e: self._run_and_go_page3())

        bot_nav = tk.Frame(body, bg=BG)
        bot_nav.pack(fill="x")
        self.p2_error_lbl = tk.Label(bot_nav, text="", bg=BG, fg=ERROR, font=("Segoe UI", 9, "bold"))
        self.p2_error_lbl.pack(side="left")
        self._primary_btn(bot_nav, "Next  →", self._run_and_go_page3, padx=26, pady=9).pack(side="right")

    def _update_selected_count(self):
        count = sum(1 for cb in self.checkboxes if cb.checked)
        self.sel_count_lbl.configure(text=f"{count} / {len(self.exercises)} exercises included")

    def _run_and_go_page3(self):
        raw = self.budget_var.get().strip()
        try:
            budget = int(raw)
        except ValueError:
            self.p2_error_lbl.configure(text="❌ Budget must be a whole number (e.g. 60).")
            return
        if budget < 0:
            self.p2_error_lbl.configure(text="❌ Budget cannot be negative.")
            return

        active_indices = [i for i, cb in enumerate(self.checkboxes) if cb.checked]
        if not active_indices:
            self.p2_error_lbl.configure(text="❌ Select at least one exercise to optimize.")
            return

        self.p2_error_lbl.configure(text="")
        self.current_budget = budget
        self.current_active_exercises = [self.exercises[i] for i in active_indices]
        try:
            self.current_table, self.current_selected = self.solve(budget, active_indices)
        except TypeError:
            self.current_active_exercises = list(self.exercises)
            self.current_table, self.current_selected = self.solve(budget)

        self._render_page3()
        self._render_page4()
        self.show_page(3)

    # ---------- PAGE 3: Results & DP Table ----------
    def _build_page3(self):
        page = tk.Frame(self.root, bg=BG)
        self.pages[3] = page

        hdr = tk.Frame(page, bg=HEADER_BG, padx=22, pady=12, highlightbackground=BORDER, highlightthickness=1)
        hdr.pack(fill="x")
        self._outline_btn(hdr, "← Back", lambda: self.show_page(2), padx=12, pady=5).pack(side="left", padx=(0, 14))

        htxt = tk.Frame(hdr, bg=HEADER_BG)
        htxt.pack(side="left")
        self.p3_hdr_title = tk.Label(htxt, text="Results: Exercise Selection Optimization", bg=HEADER_BG, fg=TEXT, font=("Segoe UI", 12, "bold"))
        self.p3_hdr_title.pack(anchor="w")
        self.p3_hdr_sub = tk.Label(htxt, text="Dynamic Programming Optimization", bg=HEADER_BG, fg=MUTED, font=("Segoe UI", 8))
        self.p3_hdr_sub.pack(anchor="w")

        outer = tk.Frame(page, bg=BG, padx=22, pady=16)
        outer.pack(fill="both", expand=True)

        main_card = tk.Frame(outer, bg=CARD, highlightbackground=BORDER, highlightthickness=1, padx=18, pady=16)
        main_card.pack(fill="both", expand=True)

        self.p3_title_lbl = tk.Label(main_card, text="Results: Exercise Selection Optimization", bg=CARD, fg=TEXT, font=("Segoe UI", 14, "bold"))
        self.p3_title_lbl.pack(anchor="w", pady=(0, 10))

        tbl_hdr = tk.Frame(main_card, bg=CARD)
        tbl_hdr.pack(fill="x", pady=(0, 6))
        tk.Label(tbl_hdr, text="DP Table", bg=CARD, fg=TEXT, font=("Segoe UI", 11)).pack(side="left")

        self.toggle_cols_btn = self._outline_btn(tbl_hdr, "Show All Steps (1-by-1)", self._toggle_table_mode, padx=10, pady=4)
        self.toggle_cols_btn.pack(side="right")

        self.dp_container = tk.Frame(main_card, bg=CARD)
        self.dp_container.pack(fill="both", expand=True, pady=(0, 12))

        # Optimal Solution Display Box
        sol_box = tk.Frame(main_card, bg=CARD_ALT, highlightbackground=BORDER, highlightthickness=1, padx=16, pady=12)
        sol_box.pack(fill="x")
        tk.Label(sol_box, text="Optimal Solution Display", bg=CARD_ALT, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 6))
        self.sol_text_lbl = tk.Label(
            sol_box, text="", bg=CARD_ALT, fg=MUTED, font=("Segoe UI", 10),
            justify="left", anchor="w",
        )
        self.sol_text_lbl.pack(anchor="w", fill="x")

        # Bottom Navigation
        bot = tk.Frame(outer, bg=BG)
        bot.pack(fill="x", pady=(12, 0))
        self._outline_btn(bot, "← Back", lambda: self.show_page(2), padx=16, pady=8).pack(side="left", padx=(0, 10))
        self._primary_btn(bot, "Save Results", self._save_results, padx=18, pady=8).pack(side="left")
        self._primary_btn(bot, "View Selected Exercises  →", lambda: self.show_page(4), padx=20, pady=8).pack(side="right")

    def _toggle_table_mode(self):
        self.show_all_cols = not self.show_all_cols
        self.toggle_cols_btn.configure(
            text="Show Key Steps (×10)" if self.show_all_cols else "Show All Steps (1-by-1)"
        )
        self._render_dp_table()

    def _render_page3(self):
        budget = self.current_budget
        self.p3_hdr_sub.configure(text=f"Dynamic Programming Optimization · Budget (×10): {budget} ({budget / 10:.1f} pts)")
        self._render_dp_table()

        max_benefit = self.current_table[-1][-1] if self.current_table else 0
        used_fatigue = sum(self.fatigue_map.get(n, 0) for n in self.current_selected) / 10
        lines = list(self.current_selected) if self.current_selected else ["No exercises fit within this fatigue budget."]
        lines.append(f"Total Benefit: {max_benefit}")
        lines.append(f"Fatigue within the budget: {used_fatigue:.1f} / {budget / 10:.1f}")
        self.sol_text_lbl.configure(text="\n".join(lines), fg=TEXT)

    def _render_dp_table(self):
        for w in self.dp_container.winfo_children():
            w.destroy()

        table = self.current_table
        if not table:
            return
        budget = len(table[0]) - 1
        row_names = ["Base / Initial"] + self.current_active_exercises
        base_row = [0] * (budget + 1)
        all_rows = [base_row] + table[1:]

        if self.show_all_cols:
            cols = ["Exercise"] + [str(c) for c in range(budget + 1)]
            tree = ttk.Treeview(self.dp_container, style="DP.Treeview", columns=cols, show="headings")
            tree.tag_configure("odd", background=CARD)
            tree.tag_configure("even", background=CARD_ALT)
            tree.tag_configure("last", background=OPT_CELL, foreground=ACCENT)

            tree.heading("Exercise", text="Exercise", anchor="w")
            tree.column("Exercise", width=165, anchor="w", stretch=False)
            for c in cols[1:]:
                tree.heading(c, text=c)
                tree.column(c, width=48, anchor="center", stretch=False)

            for idx, (rname, rvals) in enumerate(zip(row_names, all_rows)):
                tag = "last" if idx == len(all_rows) - 1 else ("odd" if idx % 2 == 0 else "even")
                tree.insert("", "end", values=[rname] + rvals, tags=(tag,))

            xs = ttk.Scrollbar(self.dp_container, orient="horizontal", command=tree.xview, style="Dark.Horizontal.TScrollbar")
            ys = ttk.Scrollbar(self.dp_container, orient="vertical", command=tree.yview, style="Dark.Vertical.TScrollbar")
            tree.configure(xscrollcommand=xs.set, yscrollcommand=ys.set)
            ys.pack(side="right", fill="y")
            xs.pack(side="bottom", fill="x")
            tree.pack(fill="both", expand=True)
            return

        # Clean full-width key-steps grid (0, 10, 20, ..., budget)
        step = self._step_size(budget)
        col_indices = list(range(0, budget + 1, step))
        if col_indices[-1] != budget:
            col_indices.append(budget)

        grid_wrap = tk.Frame(self.dp_container, bg=BORDER, padx=1, pady=1)
        grid_wrap.pack(fill="both", expand=True)
        grid_wrap.columnconfigure(0, weight=2, uniform="dpc")
        for ci in range(1, len(col_indices) + 1):
            grid_wrap.columnconfigure(ci, weight=1, uniform="dpc")

        # Header row
        headers = ["Exercise"] + [f"Budget (×10): {col_indices[0]}" if ci == 0 else str(col_indices[ci]) for ci in range(len(col_indices))]
        for ci, htext in enumerate(headers):
            tk.Label(
                grid_wrap, text=htext, bg=CARD_ALT, fg=TEXT if ci == 0 else ACCENT,
                font=("Segoe UI", 9, "bold"), anchor="w" if ci == 0 else "center",
                padx=12, pady=8,
            ).grid(row=0, column=ci, sticky="nsew", padx=(0 if ci == 0 else 1, 0), pady=(0, 1))

        for ri, (rname, rvals) in enumerate(zip(row_names, all_rows), start=1):
            grid_wrap.rowconfigure(ri, weight=1)
            row_bg = CARD if ri % 2 == 1 else "#18213d"
            tk.Label(
                grid_wrap, text=rname, bg=row_bg, fg=TEXT,
                font=("Segoe UI", 9, "bold" if ri == len(all_rows) else "normal"),
                anchor="w", padx=12, pady=7,
            ).grid(row=ri, column=0, sticky="nsew", pady=(0, 1 if ri < len(all_rows) else 0))

            for ci, b_idx in enumerate(col_indices, start=1):
                is_opt = (ri == len(all_rows) and ci == len(col_indices))
                c_bg = OPT_CELL if is_opt else row_bg
                c_fg = ACCENT if is_opt else TEXT
                c_font = ("Segoe UI", 10, "bold") if is_opt else ("Segoe UI", 9)
                tk.Label(
                    grid_wrap, text=str(rvals[b_idx]), bg=c_bg, fg=c_fg, font=c_font,
                    anchor="center", padx=8, pady=7,
                ).grid(row=ri, column=ci, sticky="nsew", padx=(1, 0), pady=(0, 1 if ri < len(all_rows) else 0))

    # ---------- PAGE 4: Recommended Workout Plan ----------
    def _build_page4(self):
        page = tk.Frame(self.root, bg=BG)
        self.pages[4] = page

        hdr = tk.Frame(page, bg=HEADER_BG, padx=22, pady=12, highlightbackground=BORDER, highlightthickness=1)
        hdr.pack(fill="x")
        self._outline_btn(hdr, "← Back", lambda: self.show_page(3), padx=12, pady=5).pack(side="left", padx=(0, 14))

        htxt = tk.Frame(hdr, bg=HEADER_BG)
        htxt.pack(side="left")
        tk.Label(htxt, text="Your Recommended Exercises", bg=HEADER_BG, fg=TEXT, font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(htxt, text="Optimal Workout Plan", bg=HEADER_BG, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w")

        outer = tk.Frame(page, bg=BG, padx=22, pady=16)
        outer.pack(fill="both", expand=True)

        card = tk.Frame(outer, bg=CARD, highlightbackground=BORDER, highlightthickness=1, padx=22, pady=18)
        card.pack(fill="both", expand=True)

        tk.Label(card, text="Your Recommended Workout", bg=CARD, fg=TEXT, font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(card, text="Selected Exercises", bg=CARD, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(8, 4))
        self.p4_sub_lbl = tk.Label(card, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 10))
        self.p4_sub_lbl.pack(anchor="w", pady=(0, 12))

        # Scrollable cards area
        canvas_wrap = tk.Frame(card, bg=CARD)
        canvas_wrap.pack(fill="both", expand=True)
        self.p4_canvas = tk.Canvas(canvas_wrap, bg=CARD, highlightthickness=0)
        p4_ys = ttk.Scrollbar(canvas_wrap, orient="vertical", command=self.p4_canvas.yview, style="Dark.Vertical.TScrollbar")
        self.p4_grid = tk.Frame(self.p4_canvas, bg=CARD)
        self.p4_grid.bind("<Configure>", lambda _e: self.p4_canvas.configure(scrollregion=self.p4_canvas.bbox("all")))
        self.p4_win_id = self.p4_canvas.create_window((0, 0), window=self.p4_grid, anchor="nw")
        self.p4_canvas.bind("<Configure>", lambda e: self.p4_canvas.itemconfigure(self.p4_win_id, width=e.width))
        self.p4_canvas.configure(yscrollcommand=p4_ys.set)
        p4_ys.pack(side="right", fill="y")
        self.p4_canvas.pack(side="left", fill="both", expand=True)

        # Summary Bar
        summary_bar = tk.Frame(card, bg=CARD_ALT, highlightbackground=BORDER, highlightthickness=1, pady=12)
        summary_bar.pack(fill="x", pady=(14, 14))
        self.p4_summary_lbl = tk.Label(summary_bar, text="", bg=CARD_ALT, fg=TEXT, font=("Segoe UI", 12, "bold"))
        self.p4_summary_lbl.pack()

        # Centered Action Buttons
        actions = tk.Frame(card, bg=CARD)
        actions.pack()
        self._primary_btn(actions, "Start Workout  ▶", self._start_workout_modal, padx=24, pady=9).pack(side="left", padx=(0, 12))
        self._outline_btn(actions, "Save Routine", self._save_routine, padx=22, pady=9).pack(side="left")

    def _render_page4(self):
        for w in self.p4_grid.winfo_children():
            w.destroy()

        budget = self.current_budget
        self.p4_sub_lbl.configure(
            text=f"Based on your budget of {budget} ({budget / 10:.1f} fatigue points), here are the exercises you should perform:"
        )

        self.p4_grid.columnconfigure(0, weight=1, uniform="p4g")
        self.p4_grid.columnconfigure(1, weight=1, uniform="p4g")

        if self.current_selected:
            for idx, name in enumerate(self.current_selected):
                b = self.benefit_map.get(name, 0)
                f = self.fatigue_map.get(name, 0)
                ex_card, _ = self._make_exercise_card(
                    self.p4_grid, name, b, f, selectable=False, badge="✓ Optimal Pick",
                )
                r, c = divmod(idx, 2)
                ex_card.grid(row=r, column=c, sticky="nsew", padx=(0 if c == 0 else 8, 8 if c == 0 else 0), pady=6)
        else:
            empty = tk.Frame(self.p4_grid, bg=CARD_ALT, highlightbackground=BORDER, highlightthickness=1, padx=24, pady=28)
            empty.grid(row=0, column=0, columnspan=2, sticky="ew", pady=10)
            tk.Label(empty, text="No exercises fit within the selected fatigue budget. Go back and increase the budget.", bg=CARD_ALT, fg=MUTED, font=("Segoe UI", 10)).pack()

        max_benefit = self.current_table[-1][-1] if self.current_table else 0
        used_fatigue = sum(self.fatigue_map.get(n, 0) for n in self.current_selected) / 10
        self.p4_summary_lbl.configure(
            text=f"Total Benefit: {max_benefit}   |   Total Fatigue: {used_fatigue:.1f} / {budget / 10:.1f}  (Budget ×10: {budget})"
        )

    def _step_size(self, budget):
        return 10 if budget <= 100 else max(20, ((budget // 8) // 10) * 10)

    # ---------- Save & Workout Actions ----------
    def _build_report_text(self, include_table=True):
        budget = self.current_budget
        max_benefit = self.current_table[-1][-1] if self.current_table else 0
        used_fatigue = sum(self.fatigue_map.get(n, 0) for n in self.current_selected) / 10
        lines = [
            "Physiotherapy Exercise Optimizer - Optimization Report",
            "=" * 54,
            f"Budget (x10): {budget}  ({budget / 10:.1f} fatigue points)",
            f"Total Benefit: {max_benefit}",
            f"Total Fatigue Used: {used_fatigue:.1f} / {budget / 10:.1f}",
            "",
            "Selected Optimal Exercises:",
        ]
        for i, name in enumerate(self.current_selected, start=1):
            lines.append(f"  {i}. {name}  (Benefit: {self.benefit_map.get(name, 0)}, Fatigue: {self.fatigue_map.get(name, 0) / 10:.1f})")
        if not self.current_selected:
            lines.append("  None")
        if include_table and self.current_table:
            lines.append("")
            lines.append("DP Table:")
            step = self._step_size(budget)
            cols = list(range(0, budget + 1, step))
            if cols[-1] != budget:
                cols.append(budget)
            lines.append("Exercise".ljust(22) + "".join(str(c).rjust(6) for c in cols))
            row_names = ["Base / Initial"] + self.current_active_exercises
            all_rows = [[0] * (budget + 1)] + self.current_table[1:]
            for rname, rvals in zip(row_names, all_rows):
                lines.append(rname.ljust(22) + "".join(str(rvals[c]).rjust(6) for c in cols))
        return "\n".join(lines) + "\n"

    def _save_results(self):
        path = filedialog.asksaveasfilename(
            title="Save Optimization Results",
            defaultextension=".txt",
            initialfile=f"dp_results_budget_{self.current_budget}.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self._build_report_text(include_table=True))
            messagebox.showinfo("Saved", f"Results saved to:\n{path}")

    def _save_routine(self):
        path = filedialog.asksaveasfilename(
            title="Save Workout Routine",
            defaultextension=".txt",
            initialfile=f"workout_routine_budget_{self.current_budget}.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self._build_report_text(include_table=False))
            messagebox.showinfo("Saved", f"Routine saved to:\n{path}")

    def _start_workout_modal(self):
        if not self.current_selected:
            messagebox.showwarning("No Exercises", "There are no exercises in this routine to start.")
            return

        win = tk.Toplevel(self.root)
        win.title("Guided Workout Session")
        win.geometry("480x420")
        win.configure(bg=BG)
        win.transient(self.root)
        win.grab_set()

        card = tk.Frame(win, bg=CARD, highlightbackground=BORDER, highlightthickness=1, padx=24, pady=22)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        state = {"idx": 0, "sec": 0, "running": True}

        step_lbl = tk.Label(card, text="", bg=CARD, fg=ACCENT, font=("Segoe UI", 9, "bold"))
        step_lbl.pack()
        img_lbl = tk.Label(card, bg=CARD)
        img_lbl.pack(pady=10)
        name_lbl = tk.Label(card, text="", bg=CARD, fg=TEXT, font=("Segoe UI", 14, "bold"))
        name_lbl.pack()
        meta_lbl = tk.Label(card, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 9))
        meta_lbl.pack(pady=(2, 8))
        timer_lbl = tk.Label(card, text="00:00", bg=CARD, fg=SUCCESS, font=("Segoe UI", 20, "bold"))
        timer_lbl.pack(pady=(0, 12))

        btn_row = tk.Frame(card, bg=CARD)
        btn_row.pack()

        def refresh():
            name = self.current_selected[state["idx"]]
            step_lbl.configure(text=f"Exercise {state['idx'] + 1} of {len(self.current_selected)}")
            photo = self.images.get(name)
            if photo:
                img_lbl.configure(image=photo)
            name_lbl.configure(text=name)
            meta_lbl.configure(
                text=f"Benefit: {self.benefit_map.get(name, 0)}  |  Fatigue: {self.fatigue_map.get(name, 0) / 10:.1f}"
            )
            next_btn.configure(
                text="Finish Session ✓" if state["idx"] == len(self.current_selected) - 1 else "Next Exercise →"
            )

        def tick():
            if not win.winfo_exists() or not state["running"]:
                return
            mins, secs = divmod(state["sec"], 60)
            timer_lbl.configure(text=f"{mins:02d}:{secs:02d}")
            state["sec"] += 1
            win.after(1000, tick)

        def advance():
            if state["idx"] < len(self.current_selected) - 1:
                state["idx"] += 1
                state["sec"] = 0
                refresh()
            else:
                state["running"] = False
                messagebox.showinfo("Session Complete", "Great job! You completed the recommended physiotherapy workout.")
                win.destroy()

        next_btn = self._primary_btn(btn_row, "Next Exercise →", advance, padx=18, pady=8)
        next_btn.pack(side="left", padx=(0, 10))
        self._outline_btn(btn_row, "Close", win.destroy, padx=14, pady=8).pack(side="left")

        refresh()
        tick()

    def _center_window(self):
        self.root.update_idletasks()
        w, h = self.root.winfo_width(), self.root.winfo_height()
        x = max(0, (self.root.winfo_screenwidth() - w) // 2)
        y = max(0, (self.root.winfo_screenheight() - h) // 2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")


def launch_gui(exercises, solve, benefits=None, fatigues=None):
    root = tk.Tk()
    PhysioApp(root, exercises, solve, benefits, fatigues)
    root.mainloop()
