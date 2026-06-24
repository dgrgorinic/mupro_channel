#!/usr/bin/env python3
"""Mupro Pipe Hanger Design Calculator - Desktop GUI with visual channel drawing."""

import tkinter as tk
from tkinter import ttk, messagebox
import math

from pipe_data import PIPE_TABLE
from channel_data import LOAD_CASES, LOAD_CASE_LABELS, PROFILES
from calculator import calc_pipe_load, find_valid_channels, best_per_profile

CLAMP_COLORS = [
    "#4A90D9", "#D94A4A", "#4AD97A", "#D9A04A",
    "#9B59B6", "#1ABC9C", "#E67E22", "#3498DB",
]


class MuproCalculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mupro Pipe Hanger Design Calculator")
        self.geometry("1200x900")
        self.minsize(1000, 800)
        self.pipes = []
        self._build_ui()

    def _build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Title.TLabel", font=("Segoe UI", 14, "bold"))
        style.configure("Section.TLabelframe.Label", font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", rowheight=24, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.configure("Result.TLabel", font=("Segoe UI", 10))

        main = ttk.Frame(self, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main, text="Mupro Pipe Hanger Design Calculator", style="Title.TLabel").pack(pady=(0, 6))

        top = ttk.Frame(main)
        top.pack(fill=tk.X)

        self._build_pipe_input(top)
        self._build_load_case(top)
        self._build_channel_drawing(main)
        self._build_pipe_table(main)
        self._build_results(main)

    # --- Pipe input ---
    def _build_pipe_input(self, parent):
        frame = ttk.LabelFrame(parent, text=" Add Pipe ", style="Section.TLabelframe", padding=8)
        frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        grid = ttk.Frame(frame)
        grid.pack(fill=tk.X)

        ttk.Label(grid, text="DN:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.dn_var = tk.StringVar(value="DN50")
        ttk.Combobox(grid, textvariable=self.dn_var, values=list(PIPE_TABLE.keys()),
                      state="readonly", width=10).grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)

        ttk.Label(grid, text="Fluid:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.fluid_var = tk.StringVar(value="water")
        ttk.Combobox(grid, textvariable=self.fluid_var, values=["empty", "water", "glycol"],
                     state="readonly", width=10).grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)

        ttk.Label(grid, text="Span [m]:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.span_var = tk.StringVar(value="1.0")
        ttk.Entry(grid, textvariable=self.span_var, width=12).grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)

        self.insul_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(grid, text="Insulation", variable=self.insul_var,
                        command=self._toggle_insul).grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=2)

        ttk.Label(grid, text="Thick [mm]:").grid(row=4, column=0, sticky=tk.W, pady=2)
        self.insul_thick_var = tk.StringVar(value="50")
        self.insul_thick_entry = ttk.Entry(grid, textvariable=self.insul_thick_var, width=12, state="disabled")
        self.insul_thick_entry.grid(row=4, column=1, sticky=tk.W, padx=5, pady=2)

        ttk.Label(grid, text="Density [kg/m³]:").grid(row=5, column=0, sticky=tk.W, pady=2)
        self.insul_dens_var = tk.StringVar(value="80")
        self.insul_dens_entry = ttk.Entry(grid, textvariable=self.insul_dens_var, width=12, state="disabled")
        self.insul_dens_entry.grid(row=5, column=1, sticky=tk.W, padx=5, pady=2)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(8, 0))
        ttk.Button(btn_frame, text="Add Pipe", command=self._add_pipe).pack(side=tk.LEFT)
        ttk.Button(btn_frame, text="Remove Selected", command=self._remove_pipe).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear All", command=self._clear_pipes).pack(side=tk.LEFT)

    def _toggle_insul(self):
        state = "normal" if self.insul_var.get() else "disabled"
        self.insul_thick_entry.config(state=state)
        self.insul_dens_entry.config(state=state)

    # --- Load case ---
    def _build_load_case(self, parent):
        frame = ttk.LabelFrame(parent, text=" Load Case & Calculate ", style="Section.TLabelframe", padding=8)
        frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=(5, 0))

        self.lc_var = tk.StringVar(value=LOAD_CASES[0])
        for lc in LOAD_CASES:
            ttk.Radiobutton(frame, text=LOAD_CASE_LABELS[lc], variable=self.lc_var,
                            value=lc).pack(anchor=tk.W, pady=2)

        ttk.Separator(frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8)

        self.total_label = ttk.Label(frame, text="Total load: — N", style="Result.TLabel")
        self.total_label.pack(anchor=tk.W, pady=(0, 5))

        ttk.Button(frame, text="Calculate", command=self._calculate).pack(fill=tk.X, pady=(0, 4))

        self.show_all_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame, text="Show all combinations", variable=self.show_all_var).pack(anchor=tk.W)

    # --- Channel drawing ---
    def _build_channel_drawing(self, parent):
        frame = ttk.LabelFrame(parent, text=" Channel View (front) ", style="Section.TLabelframe", padding=4)
        frame.pack(fill=tk.X, pady=(8, 4))

        self.canvas = tk.Canvas(frame, height=220, bg="white", relief=tk.SUNKEN, bd=1)
        self.canvas.pack(fill=tk.X)
        self.canvas.bind("<Configure>", lambda e: self._draw_channel())

    def _draw_channel(self):
        c = self.canvas
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 50:
            return

        is_cantilever = self.lc_var.get() == "1F_cantilever"
        margin_left = 80 if is_cantilever else 60
        margin_right = 60
        channel_y = 50
        channel_h = 16

        rail_x1 = margin_left
        rail_x2 = w - margin_right
        rail_len = rail_x2 - rail_x1

        # Wall bracket for cantilever
        if is_cantilever:
            wall_x = margin_left - 10
            c.create_rectangle(wall_x - 18, 10, wall_x, h - 10, fill="#888888", outline="#666666", width=2)
            c.create_text(wall_x - 9, h // 2, text="W\nA\nL\nL", font=("Segoe UI", 7, "bold"),
                          fill="white", justify=tk.CENTER)
            # Bracket triangle
            c.create_polygon(wall_x, channel_y - 5, wall_x, channel_y + channel_h + 25,
                             wall_x + 30, channel_y + channel_h + 5,
                             fill="#AAAAAA", outline="#666666", width=1)

        # Channel rail (C-profile shape)
        lip = 4
        c.create_rectangle(rail_x1, channel_y, rail_x2, channel_y + channel_h,
                           fill="#C0C0C0", outline="#404040", width=2)
        # Top lip
        c.create_rectangle(rail_x1, channel_y - lip, rail_x2, channel_y,
                           fill="#D0D0D0", outline="#404040", width=1)
        # Bottom lip (slot opening)
        slot_w = 6
        c.create_rectangle(rail_x1, channel_y + channel_h, rail_x1 + (rail_len - slot_w) // 2,
                           channel_y + channel_h + lip, fill="#D0D0D0", outline="#404040", width=1)
        c.create_rectangle(rail_x1 + (rail_len + slot_w) // 2, channel_y + channel_h,
                           rail_x2, channel_y + channel_h + lip, fill="#D0D0D0", outline="#404040", width=1)

        # Label
        c.create_text(rail_x1 + rail_len // 2, channel_y - 12, text="MPC/MPR Channel",
                      font=("Segoe UI", 8), fill="#666666")

        if not self.pipes:
            c.create_text(w // 2, channel_y + 90, text="Add pipes to see them on the channel",
                          font=("Segoe UI", 10, "italic"), fill="#999999")
            return

        # Determine scale: largest pipe OD+insulation sets the reference
        max_outer = max(p["od"] + 2 * p["insulation_mm"] for p in self.pipes)
        # Scale so largest pipe is ~70px diameter, min 30px
        scale = max(min(70 / max(max_outer, 1), 2.0), 0.3)

        n = len(self.pipes)
        spacing = rail_len / (n + 1)
        clamp_top = channel_y + channel_h + lip

        for i, p in enumerate(self.pipes):
            cx = rail_x1 + spacing * (i + 1)
            color = CLAMP_COLORS[i % len(CLAMP_COLORS)]

            od_px = p["od"] * scale
            insul_px = p["insulation_mm"] * scale
            outer_r = (od_px + 2 * insul_px) / 2
            pipe_r = od_px / 2
            inner_r = (p["od"] - 2 * p["wt"]) * scale / 2

            # Clamp bolt (threaded rod from channel slot)
            rod_bottom = clamp_top + 15 + outer_r
            c.create_line(cx, clamp_top - 2, cx, clamp_top + 10,
                          fill="#404040", width=2)

            # Clamp body (U-shape around pipe)
            clamp_cy = clamp_top + 15 + outer_r
            clamp_r = outer_r + 6
            # Draw clamp arc (bottom half circle)
            c.create_arc(cx - clamp_r, clamp_cy - clamp_r, cx + clamp_r, clamp_cy + clamp_r,
                         start=200, extent=140, style=tk.ARC, outline="#404040", width=2)
            # Clamp arms
            arm_top = clamp_top + 8
            left_arm_x = cx - clamp_r * math.sin(math.radians(20))
            right_arm_x = cx + clamp_r * math.sin(math.radians(20))
            c.create_line(left_arm_x, arm_top, left_arm_x, clamp_cy - clamp_r * 0.3,
                          fill="#404040", width=2)
            c.create_line(right_arm_x, arm_top, right_arm_x, clamp_cy - clamp_r * 0.3,
                          fill="#404040", width=2)
            # Bolt nut at top
            c.create_rectangle(cx - 4, clamp_top + 2, cx + 4, clamp_top + 8,
                               fill="#555555", outline="#333333")

            # Insulation (if any)
            if p["insulation_mm"] > 0:
                c.create_oval(cx - outer_r, clamp_cy - outer_r, cx + outer_r, clamp_cy + outer_r,
                              fill="#F5E6C8", outline="#C4A46C", width=1)

            # Pipe (steel wall)
            c.create_oval(cx - pipe_r, clamp_cy - pipe_r, cx + pipe_r, clamp_cy + pipe_r,
                          fill="#707070", outline="#404040", width=1)

            # Pipe bore (inside)
            if inner_r > 2:
                if p["fluid"] == "water":
                    bore_color = "#A0C8E8"
                elif p["fluid"] == "glycol":
                    bore_color = "#C8E8A0"
                else:
                    bore_color = "#E0E0E0"
                c.create_oval(cx - inner_r, clamp_cy - inner_r, cx + inner_r, clamp_cy + inner_r,
                              fill=bore_color, outline="#808080", width=1)

            # Labels
            label_y = clamp_cy + outer_r + 14
            c.create_text(cx, label_y, text=p["dn"], font=("Segoe UI", 9, "bold"), fill=color)
            c.create_text(cx, label_y + 14, text=f"{p['force_n']:.0f} N",
                          font=("Segoe UI", 8), fill="#444444")
            if p["insulation_mm"] > 0:
                c.create_text(cx, label_y + 26, text=f"ins {p['insulation_mm']:.0f}mm",
                              font=("Segoe UI", 7), fill="#998866")

    # --- Pipe list table ---
    def _build_pipe_table(self, parent):
        frame = ttk.LabelFrame(parent, text=" Pipes on Channel ", style="Section.TLabelframe", padding=4)
        frame.pack(fill=tk.X, pady=(4, 4))

        cols = ("dn", "od", "wt", "fluid", "span", "insul", "pipe_kg", "fluid_kg", "insul_kg", "force")
        headers = ("#", "DN", "OD [mm]", "WT [mm]", "Fluid", "Span [m]", "Insul [mm]",
                   "Pipe [kg/m]", "Fluid [kg/m]", "Insul [kg/m]", "Force [N]")

        self.pipe_tree = ttk.Treeview(frame, columns=cols, show="headings", height=4)
        for col, hdr in zip(cols, headers[1:]):
            self.pipe_tree.heading(col, text=hdr)
            self.pipe_tree.column(col, width=90, anchor=tk.CENTER)
        self.pipe_tree.pack(fill=tk.X)

    # --- Results table ---
    def _build_results(self, parent):
        frame = ttk.LabelFrame(parent, text=" Channel Recommendations ", style="Section.TLabelframe", padding=4)
        frame.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

        cols = ("profile", "length", "m_max", "max_load", "actual_load", "margin")
        headers = ("Profile", "Length [mm]", "M_max [Nmm]", "Max Load [N]", "Actual Load [N]", "Margin [%]")

        self.result_tree = ttk.Treeview(frame, columns=cols, show="headings", height=8)
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.result_tree.yview)
        self.result_tree.configure(yscrollcommand=scrollbar.set)

        for col, hdr in zip(cols, headers):
            self.result_tree.heading(col, text=hdr)
            self.result_tree.column(col, width=130, anchor=tk.CENTER)

        self.result_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.result_tree.tag_configure("safe", foreground="green")
        self.result_tree.tag_configure("caution", foreground="#CC8800")
        self.result_tree.tag_configure("tight", foreground="red")
        self.result_tree.tag_configure("best", foreground="green", font=("Segoe UI", 9, "bold"))

    # --- Actions ---
    def _add_pipe(self):
        try:
            span = float(self.span_var.get())
            insul_thick = float(self.insul_thick_var.get()) if self.insul_var.get() else 0
            insul_dens = float(self.insul_dens_var.get()) if self.insul_var.get() else 0
        except ValueError:
            messagebox.showerror("Input Error", "Span, insulation thickness and density must be numbers.")
            return

        pipe = calc_pipe_load(self.dn_var.get(), self.fluid_var.get(), span, insul_thick, insul_dens)
        self.pipes.append(pipe)
        self._refresh_pipe_table()
        self._draw_channel()

    def _remove_pipe(self):
        sel = self.pipe_tree.selection()
        if not sel:
            return
        idx = self.pipe_tree.index(sel[0])
        self.pipes.pop(idx)
        self._refresh_pipe_table()
        self._draw_channel()

    def _clear_pipes(self):
        self.pipes.clear()
        self._refresh_pipe_table()
        self._draw_channel()
        for item in self.result_tree.get_children():
            self.result_tree.delete(item)
        self.total_label.config(text="Total load: — N")

    def _refresh_pipe_table(self):
        for item in self.pipe_tree.get_children():
            self.pipe_tree.delete(item)
        for p in self.pipes:
            self.pipe_tree.insert("", tk.END, values=(
                p["dn"],
                f"{p['od']:.1f}",
                f"{p['wt']:.2f}",
                p["fluid"],
                f"{p['span_m']:.1f}",
                f"{p['insulation_mm']:.0f}" if p["insulation_mm"] > 0 else "-",
                f"{p['weight_pipe_kg_m']:.3f}",
                f"{p['weight_fluid_kg_m']:.3f}",
                f"{p['weight_insul_kg_m']:.3f}" if p["weight_insul_kg_m"] > 0 else "-",
                f"{p['force_n']:.1f}",
            ))

    def _calculate(self):
        if not self.pipes:
            messagebox.showwarning("No Pipes", "Add at least one pipe before calculating.")
            return

        total_force = sum(p["force_n"] for p in self.pipes)
        self.total_label.config(text=f"Total load: {total_force:.1f} N  ({total_force / 9.81:.2f} kg)")

        load_case = self.lc_var.get()
        all_results = find_valid_channels(total_force, load_case)

        for item in self.result_tree.get_children():
            self.result_tree.delete(item)

        if not all_results:
            messagebox.showwarning("No Solution",
                                   f"No valid channel/length combination for {total_force:.1f} N.\n"
                                   "Load exceeds all available profiles.")
            return

        best = {r["profile"]: r["length_mm"] for r in best_per_profile(all_results)}
        display = all_results if self.show_all_var.get() else best_per_profile(all_results)

        for r in display:
            is_best = (r["length_mm"] == best.get(r["profile"]))
            if r["margin_pct"] >= 20:
                tag = "best" if is_best else "safe"
            elif r["margin_pct"] >= 10:
                tag = "caution"
            else:
                tag = "tight"

            self.result_tree.insert("", tk.END, values=(
                r["profile"],
                r["length_mm"],
                f"{r['m_max']:,}",
                f"{r['max_load_n']:,}",
                f"{r['actual_load_n']:.1f}",
                f"{r['margin_pct']:.1f}%",
            ), tags=(tag,))

        self._draw_channel()


if __name__ == "__main__":
    app = MuproCalculator()
    app.mainloop()
