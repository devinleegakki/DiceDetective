# -*- coding: utf-8 -*-
"""Dice Detective - student interface (Tkinter, no third-party dependencies, offline-ready)

Run:
    python ui/dice_detective_app.py
To hide the console window:
    pythonw ui/dice_detective_app.py

Unlike the old HTML version, this interface imports dice_core directly,
so the UI and engine are one implementation.
"""
import inspect
import os
import sys
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import dice_core as core  # noqa: E402

# ---------------- Design tokens (shared with the HTML version) ----------------
PAPER = "#F2F4F1"
PANEL = "#E9EDE8"
INK = "#14232B"
INK2 = "#445560"
INK3 = "#7B8890"
RULE = "#C3CDC6"
RED = "#A8321F"
RED_BG = "#F2DFDA"
YELLOW = "#EFD98A"
YELLOW_BG = "#F6EBC0"

FAMILIES = {}

# Global type scale：1.22 → body ~16.7px, headings ~37px (readable on projectors and high-DPI screens)
SCALE = 1.22


def _pt(size):
    return max(7, int(round(size * SCALE)))


def fd(size, weight="normal"):
    return (FAMILIES["display"], _pt(size), weight)


def fm(size, weight="normal"):
    return (FAMILIES["mono"], _pt(size), weight)


def fb(size, weight="normal"):
    return (FAMILIES["body"], _pt(size), weight)


def pick_fonts():
    fam = set(tkfont.families())
    FAMILIES["display"] = "Bahnschrift" if "Bahnschrift" in fam else (
        "Segoe UI Semibold" if "Segoe UI Semibold" in fam else "Segoe UI")
    FAMILIES["mono"] = "Consolas" if "Consolas" in fam else "Courier New"
    FAMILIES["body"] = "Segoe UI" if "Segoe UI" in fam else "Arial"


# ---------------- Shared widgets ----------------
def hairline(parent, color=RULE):
    f = tk.Frame(parent, height=1, bg=color)
    return f


def flat_button(parent, text, command=None, kind="plain", **kw):
    """kind: plain | primary | quiet"""
    if kind == "primary":
        bg, fg, abg = INK, PAPER, "#20343E"
        bd, hb = 0, 0
        font = fb(11, "bold")
        pad = (22, 11)
    elif kind == "quiet":
        bg, fg, abg = PAPER, INK3, PANEL
        bd, hb = 0, 0
        font = fm(8)
        pad = (0, 3)
    else:
        bg, fg, abg = PANEL, INK2, "#DCE2DC"
        bd, hb = 0, 1
        font = fm(9)
        pad = (12, 7)
    b = tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                  activebackground=abg, activeforeground=(PAPER if kind == "primary" else INK),
                  relief="flat", bd=bd, highlightthickness=hb,
                  highlightbackground=RULE, highlightcolor=RED,
                  font=font, cursor="hand2", padx=pad[0], pady=pad[1],
                  disabledforeground=INK3, **kw)
    return b


def enable_dpi_awareness():
    """On Windows, render Tk at physical pixels on high-DPI displays."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
        return
    except Exception:
        pass
    try:
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


class DiceDetective(tk.Tk):
    STAGES = ["Set up", "Guess & run", "Case files", "One more file"]

    def __init__(self):
        enable_dpi_awareness()
        super().__init__()
        pick_fonts()
        # Fixed type scale：make 10pt ~13px on all DPI settings
        try:
            self.tk.call("tk", "scaling", 1.3333)
        except tk.TclError:
            pass
        self.title("Dice Detective — case file")
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w = min(1260, max(1000, sw - 90))
        h = min(840, max(660, sh - 90))
        self.geometry("%dx%d+%d+%d" % (w, h, max(0, (sw - w) // 2), max(0, (sh - h) // 3)))
        self.minsize(min(1000, w), min(660, h))
        self.configure(bg=PAPER)
        self.flow = []          # labels whose wrap length follows the window width
        self._init_style()

        # ---- State ----
        self.weights = [1] * 6
        self.n = 300
        self.tol = 0.40
        self.guess = None
        self.counts = None
        self.ran = False
        self.stage = 1
        self.called = None

        self.case = {}
        for key, fb_counts in (("A", [46, 42, 51, 57, 55, 49]),
                               ("B", [31, 35, 32, 27, 29, 146]),
                               ("C", [56, 53, 49, 23, 59, 60])):
            counts, n, ok = core.read_case("mystery_%s.csv" % key, fb_counts, 300)
            self.case[key] = {"counts": counts, "n": n, "loaded": key != "A", "src": ok}
        d_counts, d_n, _ = core.read_case("mystery_D.csv", [8, 6, 9, 12, 8, 17], 60)
        self.case["D"] = {"counts": d_counts, "n": d_n, "loaded": False}
        self.file_state = {k: {"verdict": None, "picks": [], "done": False, "correct": None}
                           for k in "ABC"}
        self.card_cv = {}
        self.files_done = 0
        self.twist_answered = False
        self.rerolled = False

        self._build()

    # ================= Structure =================
    def _init_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("DD.Vertical.TScrollbar", background=INK3, troughcolor=PANEL,
                        bordercolor=PANEL, arrowcolor=INK3, darkcolor=INK3,
                        lightcolor=INK3, width=12)
        style.map("DD.Vertical.TScrollbar", background=[("active", INK2)])

    def _make_scroll(self, parent, width=None, manager="pack"):
        """Make parent vertically scrollable and return (canvas, bar, inner)"""
        cv = tk.Canvas(parent, bg=PAPER, highlightthickness=0)
        if width:
            cv.configure(width=width)
        bar = ttk.Scrollbar(parent, orient="vertical", style="DD.Vertical.TScrollbar",
                            command=cv.yview)
        cv.configure(yscrollcommand=lambda f, l: self._toggle_bar(bar, f, l, manager))
        inner = tk.Frame(cv, bg=PAPER)
        win = cv.create_window((0, 0), window=inner, anchor="nw")
        cv.win_id = win
        inner.bind("<Configure>", lambda e: self._refresh_scroll(cv))
        cv.bind("<Configure>", lambda e: cv.itemconfigure(win, width=e.width))
        return cv, bar, inner

    def _refresh_scroll(self, cv, extra=18):
        b = cv.bbox("all")
        if b:
            cv.configure(scrollregion=(b[0], b[1], b[2], b[3] + extra))

    def _toggle_bar(self, bar, first, last, manager="pack"):
        need = not (float(first) <= 0.0 and float(last) >= 1.0)
        shown = bool(bar.winfo_manager())
        if need and not shown:
            if manager == "grid":
                bar.grid(row=0, column=1, sticky="ns")
            else:
                bar.pack(side="right", fill="y")
        elif not need and shown:
            bar.pack_forget()
            bar.grid_remove()

    def _build(self):
        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Top bar
        top = tk.Frame(self, bg=PAPER)
        top.grid(row=0, column=0, sticky="ew", padx=26, pady=(16, 11))
        top.grid_columnconfigure(1, weight=1)
        tk.Label(top, text="DICE DETECTIVE", bg=PAPER, fg=INK,
                 font=fd(17, "bold")).grid(row=0, column=0, sticky="w")
        tk.Label(top, text="CASE FILE  ·  PROBABILITY & EVIDENCE", bg=PAPER, fg=INK3,
                 font=fm(8)).grid(row=0, column=1, sticky="w", padx=(14, 0))
        tk.Label(top, text="P6  ·  40 MIN", bg=PAPER, fg=INK2,
                 font=fm(8)).grid(row=0, column=2, sticky="e")
        hairline(self, INK).grid(row=1, column=0, sticky="ew")

        # Stage bar
        strip = tk.Frame(self, bg=PAPER)
        strip.grid(row=2, column=0, sticky="ew", padx=26)
        self.stage_btns = []
        for i, name in enumerate(self.STAGES, start=1):
            cell = tk.Frame(strip, bg=PAPER)
            cell.grid(row=0, column=i - 1, sticky="w", padx=(0, 22))
            lab = tk.Label(cell, text=name.upper(), bg=PAPER, fg=INK3,
                           font=fm(8), cursor="hand2", pady=9)
            lab.pack()
            bar = tk.Frame(cell, height=2, bg=PAPER)
            bar.pack(fill="x")
            lab.bind("<Button-1>", lambda e, n=i: self.go(n))
            self.stage_btns.append((lab, bar))
        hairline(self).grid(row=2, column=0, sticky="sew", padx=26)

        # Main content
        body = tk.Frame(self, bg=PAPER)
        body.grid(row=3, column=0, sticky="nsew", padx=26)
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(2, weight=1)

        railwrap = tk.Frame(body, bg=PAPER, width=300)
        railwrap.grid(row=0, column=0, sticky="ns", pady=(18, 0))
        railwrap.grid_propagate(False)
        self.rail_cv, self.rail_bar, self.rail = self._make_scroll(railwrap, width=300)
        self.rail_cv.pack(side="left", fill="both", expand=True)
        tk.Frame(body, width=1, bg=RULE).grid(row=0, column=1, sticky="ns", padx=(0, 26))

        work = tk.Frame(body, bg=PAPER)
        work.grid(row=0, column=2, sticky="nsew", pady=(18, 0))
        work.grid_rowconfigure(0, weight=1)
        work.grid_columnconfigure(0, weight=1)

        # Scrollable right panel keeps content visible on small screens
        self.wcv, self.wbar, self.work_host = self._make_scroll(work, manager="grid")
        self.wcv.grid(row=0, column=0, sticky="nsew")
        self._wh = self.wcv.win_id
        self.wcv.bind("<Configure>", self._sync_width)
        self.bind_all("<MouseWheel>", self._on_wheel)
        self.work_host.grid_columnconfigure(0, weight=1)

        self._build_rail()
        self.panels = {}
        for i in (1, 2, 3, 4):
            p = tk.Frame(self.work_host, bg=PAPER)
            self.panels[i] = p
        self._build_stage1(self.panels[1])
        self._build_stage2(self.panels[2])
        self._build_stage3(self.panels[3])
        self._build_stage4(self.panels[4])
        self.go(1)

    # ================= Left parameter rail =================
    def _build_rail(self):
        # 1 Weights
        self.blk_die = tk.Frame(self.rail, bg=PAPER)
        self.blk_die.pack(fill="x")
        tk.Label(self.blk_die, text="THE DIE'S CHARACTER", bg=PAPER, fg=INK,
                 font=fd(11, "bold")).pack(anchor="w")
        tk.Label(self.blk_die, bg=PAPER, fg=INK2, font=fb(9), justify="left",
                 wraplength=282,
                 text="Six weights. All 1s means every face is equally likely. "
                      "Raise one and that face starts to win.").pack(anchor="w", pady=(3, 8))
        head = tk.Frame(self.blk_die, bg=PAPER)
        head.pack(fill="x")
        tk.Label(head, text="FACE", bg=PAPER, fg=INK3, font=fm(7)).pack(side="left", padx=(0, 26))
        tk.Label(head, text="WEIGHT", bg=PAPER, fg=INK3, font=fm(7)).pack(side="left")
        self.die_rows = []
        for i in range(6):
            row = tk.Frame(self.blk_die, bg=PAPER)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=str(i + 1), bg=PAPER, fg=INK3, font=fm(9),
                     width=2, relief="flat", bd=0).pack(side="left")
            minus = flat_button(row, "\u2212", lambda i=i: self.bump(i, -1))
            minus.configure(width=2, padx=4, pady=1)
            minus.pack(side="left", padx=(2, 0))
            val = tk.Label(row, text="1", bg=PAPER, fg=INK, font=fd(13, "bold"), width=3, anchor="e")
            val.pack(side="left", padx=2)
            plus = flat_button(row, "+", lambda i=i: self.bump(i, 1))
            plus.configure(width=2, padx=4, pady=1)
            plus.pack(side="left")
            self.die_rows.append((minus, val, plus))
        hairline(self.rail).pack(fill="x", pady=12)

        # 2 Number of rolls
        self.blk_n = tk.Frame(self.rail, bg=PAPER)
        self.blk_n.pack(fill="x")
        tk.Label(self.blk_n, text="EVIDENCE", bg=PAPER, fg=INK,
                 font=fd(11, "bold")).pack(anchor="w")
        tk.Label(self.blk_n, bg=PAPER, fg=INK2, font=fb(9), justify="left", wraplength=282,
                 text="How many rolls before you decide?").pack(anchor="w", pady=(3, 8))
        self.seg_n = self._seg(self.blk_n, [("30", 30), ("60", 60), ("300", 300), ("600", 600)],
                               self.n, self.set_n)
        hairline(self.rail).pack(fill="x", pady=12)

        # 3 Strictness
        self.blk_tol = tk.Frame(self.rail, bg=PAPER)
        self.blk_tol.pack(fill="x")
        tk.Label(self.blk_tol, text="HOW STRICT", bg=PAPER, fg=INK,
                 font=fd(11, "bold")).pack(anchor="w")
        tk.Label(self.blk_tol, bg=PAPER, fg=INK2, font=fb(9), justify="left", wraplength=282,
                 text='A face is "off" when it lands this far from expected.'
                 ).pack(anchor="w", pady=(3, 8))
        self.seg_tol = self._seg(self.blk_tol, [("30%", 0.30), ("40%", 0.40), ("50%", 0.50)],
                                 self.tol, self.set_tol)

        self.btn_reset = flat_button(self.rail, "RESET TO A FAIR DIE", self.reset, kind="quiet")
        self.btn_reset.pack(anchor="w", pady=(14, 0))

    def _seg(self, parent, items, current, cmd):
        bar = tk.Frame(parent, bg=PAPER)
        bar.pack(fill="x")
        btns = []
        for label, value in items:
            b = flat_button(bar, label, lambda v=value: cmd(v))
            b.pack(side="left", expand=True, fill="x", padx=(0, 3))
            btns.append((b, value))
        self._paint_seg(btns, current)
        return btns

    def _paint_seg(self, btns, current):
        for b, v in btns:
            on = (v == current)
            b.configure(bg=INK if on else PANEL, fg=PAPER if on else INK2,
                        activebackground=INK if on else "#DCE2DC",
                        highlightbackground=INK if on else RULE)

    # ================= Stage 1 =================
    def _build_stage1(self, root):
        p = root
        tk.Label(p, text="STAGE ONE", bg=PAPER, fg=RED, font=fm(8)).pack(anchor="w")
        tk.Label(p, bg=PAPER, fg=INK, font=fd(23, "bold"), justify="left", anchor="w",
                 text="Two dice look the same.\nOne of them is loaded.").pack(anchor="w", pady=(6, 12))
        self.s1_lede = tk.Label(p, bg=PAPER, fg=INK2, font=fb(10), justify="left", anchor="w",
                                wraplength=640,
                                text="You cannot see the difference, and ten rolls won't tell you "
                                     "either. So we build a die whose unfairness is written down as "
                                     "six numbers — then let the numbers show it.\n\n"
                                     "Set the six weights on the left. All 1s is a fair die. Change "
                                     "one to 5 and that face will come up roughly five times as often.")
        self.s1_lede.pack(anchor="w")
        self.flow.append((self.s1_lede, 0.98))
        row = tk.Frame(p, bg=PAPER)
        row.pack(anchor="w", pady=(22, 0))
        flat_button(row, "Lock it in", lambda: self.go(2), kind="primary").pack(side="left")
        tk.Label(row, text="Next: guess before you run", bg=PAPER, fg=INK3,
                 font=fm(8)).pack(side="left", padx=12)

    # ================= Stage 2 =================
    def _build_stage2(self, root):
        p = root
        tk.Label(p, text="STAGE TWO", bg=PAPER, fg=RED, font=fm(8)).pack(anchor="w")
        tk.Label(p, text="Guess first. Then run it.", bg=PAPER, fg=INK,
                 font=fd(23, "bold")).pack(anchor="w", pady=(6, 10))
        self.s2_lede = tk.Label(p, bg=PAPER, fg=INK2, font=fb(10), justify="left", anchor="w",
                                wraplength=640,
                                text="Tap the face you think will show up most. "
                                     "Only then can you run the experiment.")
        self.s2_lede.pack(anchor="w")
        self.flow.append((self.s2_lede, 0.98))

        cap = tk.Frame(p, bg=PAPER)
        cap.pack(fill="x", pady=(22, 0))
        tk.Label(cap, text="TIMES EACH FACE CAME UP", bg=PAPER, fg=INK2,
                 font=fm(8)).pack(side="left")
        self.s2_expect = tk.Label(cap, text="", bg=PAPER, fg=INK2, font=fm(8))
        self.s2_expect.pack(side="right")
        hairline(p, INK).pack(fill="x", pady=(6, 0))

        self.cv2 = tk.Canvas(p, bg=PAPER, highlightthickness=0, height=272)
        self.cv2.pack(fill="x", pady=(4, 0))
        self.cv2.bind("<Configure>", lambda e: self._redraw(2))

        self.s2_verdict = self._verdict_block(p)
        acts = tk.Frame(p, bg=PAPER)
        acts.pack(anchor="w", pady=(18, 0))
        self.btn_run = flat_button(acts, "Run the experiment", self.run_experiment, kind="primary")
        self.btn_run.pack(side="left")
        self.btn_tofiles = flat_button(acts, "Open the case files", lambda: self.go(3))
        self.btn_tofiles.configure(highlightbackground=INK2, fg=INK)
        self.s2_hint = tk.Label(acts, text="Pick a face above to unlock", bg=PAPER,
                                fg=INK3, font=fm(8))
        self.s2_hint.pack(side="left", padx=12)
    # ================= Stage 3 =================
    def _build_stage3(self, root):
        p = root
        tk.Label(p, text="STAGE THREE", bg=PAPER, fg=RED, font=fm(8)).pack(anchor="w")
        tk.Label(p, text="Three files came in. Judge each one.", bg=PAPER, fg=INK,
                 font=fd(23, "bold")).pack(anchor="w", pady=(6, 10))
        intro3 = tk.Label(p, bg=PAPER, fg=INK2, font=fb(10), justify="left", anchor="w", wraplength=680,
                          text="Each file is a record of rolls from an unknown die. Look at its shape, "
                               "pick a verdict, then tap the two bars you would show the class. A face "
                               "is off when it lands more than 40% away from expected.")
        intro3.pack(anchor="w")
        self.flow.append((intro3, 0.98))

        self.cards_host = tk.Frame(p, bg=PAPER)
        self.cards_host.pack(fill="x", pady=(18, 0))
        for c in range(3):
            self.cards_host.grid_columnconfigure(c, weight=1, uniform="card")

        acts = tk.Frame(p, bg=PAPER)
        acts.pack(anchor="w", pady=(16, 0))
        self.btn_seal = flat_button(acts, "Seal these files", lambda: self.go(4), kind="primary")
        self.btn_seal.pack(side="left")
        self.s3_hint = tk.Label(acts, text="0 of 3 judged", bg=PAPER, fg=INK3, font=fm(8))
        self.s3_hint.pack(side="left", padx=12)

    # ================= Stage 4 =================
    def _build_stage4(self, root):
        p = root
        tk.Label(p, text="STAGE FOUR", bg=PAPER, fg=RED, font=fm(8)).pack(anchor="w")
        tk.Label(p, text="A fourth file just arrived.\nIt comes from a fair die.", bg=PAPER,
                 fg=INK, font=fd(23, "bold"), justify="left").pack(anchor="w", pady=(6, 10))
        tk.Label(p, text="Run your rule on it before you read any further.", bg=PAPER,
                 fg=INK2, font=fb(10)).pack(anchor="w")

        cap = tk.Frame(p, bg=PAPER)
        cap.pack(fill="x", pady=(18, 0))
        tk.Label(cap, text="FILE D — ROLLS FROM A DIE WE KNOW IS FAIR", bg=PAPER,
                 fg=INK2, font=fm(8)).pack(side="left")
        self.s4_expect = tk.Label(cap, text="", bg=PAPER, fg=INK2, font=fm(8))
        self.s4_expect.pack(side="right")
        hairline(p, INK).pack(fill="x", pady=(6, 0))

        self.cv4 = tk.Canvas(p, bg=PAPER, highlightthickness=0, height=224)
        self.cv4.pack(fill="x", pady=(4, 0))
        self.cv4.bind("<Configure>", lambda e: self._redraw(4))

        self.prev_lbl = tk.Label(p, text="", bg=PAPER, fg=INK3, font=fm(8), justify="left",
                                 anchor="w", wraplength=560)
        self.flow.append((self.prev_lbl, 0.95))
        self.s4_verdict = self._verdict_block(p)

        acts = tk.Frame(p, bg=PAPER)
        acts.pack(anchor="w", pady=(14, 0))
        self.btn_reroll = flat_button(acts, "Roll a fair die 300 times instead", self.reroll,
                                      kind="primary")
        self.btn_reroll.pack(side="left")
        self.s4_hint = tk.Label(acts, text="Same die. More rolls.", bg=PAPER, fg=INK3, font=fm(8))
        self.s4_hint.pack(side="left", padx=12)

        self.twist_box = tk.Frame(p, bg=PAPER)
        tk.Label(self.twist_box, text="The die never changed. So what did?", bg=PAPER, fg=INK,
                 font=fd(16, "bold")).pack(anchor="w", pady=(20, 10))
        self.opts = {}
        for key, label in (("die", "The die"),
                           ("evidence", "The amount of evidence"),
                           ("rule", "The rule")):
            row = tk.Frame(self.twist_box, bg=PAPER, highlightthickness=1,
                           highlightbackground=RULE)
            row.pack(fill="x", pady=3)
            lab = tk.Label(row, text=label, bg=PAPER, fg=INK, font=fb(10), anchor="w", padx=12, pady=9)
            lab.pack(side="left", fill="x", expand=True)
            tag = tk.Label(row, text="", bg=PAPER, fg=INK3, font=fm(7), padx=12)
            tag.pack(side="right")
            for w in (row, lab, tag):
                w.bind("<Button-1>", lambda e, k=key: self.answer(k))
            row.bind("<Enter>", lambda e, r=row: r.configure(highlightbackground=INK))
            row.bind("<Leave>", lambda e, r=row: r.configure(
                highlightbackground=RULE if r.cget("highlightbackground") == INK else r.cget("highlightbackground")))
            self.opts[key] = (row, lab, tag)

        self.twist_feedback = self._verdict_block(self.twist_box)
        self.closing = tk.Frame(self.twist_box, bg=PAPER)
        hairline(self.closing, INK).pack(fill="x", pady=(18, 12))
        tk.Label(self.closing, text="A rule is only as good as the evidence behind it.",
                 bg=PAPER, fg=INK, font=fd(15, "bold"), justify="left", anchor="w",
                 wraplength=560).pack(anchor="w")
        tk.Label(self.closing, bg=PAPER, fg=INK2, font=fb(9), justify="left", anchor="w",
                 wraplength=600,
                 text="This window runs dice_core.py directly — the same simulate() and judge() "
                      "that dice_lab.py teaches. The whole module lives in one engine, "
                      "not two."
                 ).pack(anchor="w", pady=(8, 0))

    # ---------------- Verdict block ----------------
    def _verdict_block(self, parent):
        holder = tk.Frame(parent, bg=PAPER)
        holder.pack(fill="x")                      # fixed position; visibility is controlled internally
        wrap = tk.Frame(holder, bg=PAPER)
        bar = tk.Frame(wrap, width=3, bg=INK)
        bar.pack(side="left", fill="y")
        inner = tk.Frame(wrap, bg=PANEL)
        inner.pack(side="left", fill="both", expand=True)
        head = tk.Frame(inner, bg=PANEL)
        head.pack(fill="x", padx=16, pady=(12, 0))
        title = tk.Label(head, text="", bg=PANEL, fg=INK, font=fd(11, "bold"))
        title.pack(side="left")
        stamp = tk.Label(head, text="", bg=PANEL, fg=RED, font=fm(7),
                         highlightthickness=1, highlightbackground=RED, padx=6)
        body = tk.Label(inner, text="", bg=PANEL, fg=INK2, font=fb(9), justify="left",
                        anchor="w", wraplength=520)
        body.pack(fill="x", padx=16, pady=(2, 12))
        self.flow.append((body, 0.9))
        return {"holder": holder, "wrap": wrap, "bar": bar, "inner": inner,
                "head": head, "title": title, "stamp": stamp, "body": body, "shown": False}

    def _show_verdict(self, v, title, body, stamp="", bad=False, show=True):
        if not show:
            v["wrap"].pack_forget()
            v["shown"] = False
            return
        v["wrap"].pack(fill="x", pady=(16, 0))
        v["shown"] = True
        bg = RED_BG if bad else PANEL
        for w in (v["inner"], v["head"], v["title"], v["stamp"], v["body"]):
            w.configure(bg=bg)
        v["bar"].configure(bg=RED if bad else INK)
        v["title"].configure(text=title)
        if stamp:
            v["stamp"].configure(text=stamp)
            v["stamp"].pack(side="left", padx=(10, 0))
        else:
            v["stamp"].pack_forget()
        v["body"].configure(text=body)

    # ================= State updates =================
    def bump(self, i, d):
        self.weights[i] = max(1, min(6, self.weights[i] + d))
        self._paint_die()
        self._kill_result()

    def _paint_die(self):
        for i, (minus, val, plus) in enumerate(self.die_rows):
            val.configure(text=str(self.weights[i]))
            minus.configure(state="disabled" if self.weights[i] <= 1 else "normal")
            plus.configure(state="disabled" if self.weights[i] >= 6 else "normal")

    def set_n(self, v):
        if v == self.n:
            return
        self.n = v
        self._paint_seg(self.seg_n, self.n)
        self._kill_result()

    def set_tol(self, v):
        if v == self.tol:
            return
        self.tol = v
        self._paint_seg(self.seg_tol, self.tol)
        self._kill_result()
        if self.stage == 4:
            self._paint_stage4()

    def reset(self):
        self.weights = [1] * 6
        self.n = 300
        self.tol = 0.40
        self._paint_die()
        self._paint_seg(self.seg_n, self.n)
        self._paint_seg(self.seg_tol, self.tol)
        self._kill_result()

    def _kill_result(self):
        """Changing parameters invalidates the previous result"""
        if self.stage == 2 and self.ran:
            self.ran = False
            self.counts = None
            self.btn_run.pack(side="left")
            self.btn_tofiles.pack_forget()
            self.s2_expect.configure(text="")
            self.s2_lede.configure(text="Tap the face you think will show up most. "
                                        "Only then can you run the experiment.")
            self._show_verdict(self.s2_verdict, "", "", show=False)
            self._draw_guess(self.cv2)

    # ================= Scrolling =================
    def _sync_scroll(self, _=None):
        self._refresh_scroll(self.wcv)

    def _in(self, widget, ancestor):
        while widget is not None:
            if widget is ancestor:
                return True
            widget = getattr(widget, "master", None)
        return False

    def _on_wheel(self, e):
        # Mouse-wheel events go to the widget under the pointer, so detect its panel first
        w = self.winfo_containing(e.x_root, e.y_root)
        if self._in(w, self.rail):
            self.rail_cv.yview_scroll(int(-e.delta / 120), "units")
        elif self._in(w, self.work_host):
            self.wcv.yview_scroll(int(-e.delta / 120), "units")

    def _sync_width(self, e):
        self.wcv.itemconfigure(self._wh, width=e.width)
        wrap = max(280, e.width - 6)
        for lab, ratio in self.flow:
            try:
                lab.configure(wraplength=int(wrap * ratio))
            except tk.TclError:
                pass

    # ================= Stage switching =================
    def go(self, n):
        if n == 4 and self.files_done < 3 and self.stage != 4:
            return
        self.stage = n
        for i, panel in self.panels.items():
            if i == n:
                panel.grid(row=0, column=0, sticky="nsew")
            else:
                panel.grid_remove()
        for i, (lab, bar) in enumerate(self.stage_btns, start=1):
            lab.configure(fg=INK if i == n else INK3)
            bar.configure(bg=RED if i == n else PAPER)
        # Dim the Stage 4 label until it is unlocked
        if self.files_done < 3:
            self.stage_btns[3][0].configure(fg="#AEB8B2")
        locked = n >= 3
        for blk in (self.blk_die, self.blk_n, self.blk_tol):
            self._enable_tree(blk, not locked)
        self.btn_reset.configure(state="disabled" if locked else "normal")

        if n == 2 and not self.ran:
            self._draw_guess(self.cv2)
        if n == 3:
            self._paint_cards()
        if n == 4:
            self._paint_stage4()

    def _enable_tree(self, w, enabled):
        for child in w.winfo_children():
            try:
                child.configure(state="normal" if enabled else "disabled")
            except tk.TclError:
                pass
            self._enable_tree(child, enabled)

    # ================= Charts =================
    def _redraw(self, which):
        if which == 2:
            if self.ran and self.counts:
                self._draw_chart(self.cv2, self.counts, self.n, self.tol, self.guess)
            else:
                self._draw_guess(self.cv2)
        elif which == 4:
            d = self.case["D"]
            self._draw_chart(self.cv4, d["counts"], d["n"], self.tol, None)

    def _geom(self, cv):
        cv.update_idletasks()
        w = max(cv.winfo_width(), 240)
        h = max(cv.winfo_height(), 150)
        return w, h

    def _draw_guess(self, cv):
        cv.delete("all")
        w, h = self._geom(cv)
        colw = w / 6.0
        top, bot = h - 158, h - 72
        for i in range(6):
            x0 = colw * i + colw * 0.13
            x1 = colw * (i + 1) - colw * 0.13
            on = (self.guess == i)
            tag = "col%d" % i
            if on:
                cv.create_rectangle(x0, top, x1, bot, fill=YELLOW_BG, outline=RED,
                                    width=1, tags=(tag,))
            else:
                cv.create_rectangle(x0, top, x1, bot, fill=PAPER, outline=RULE,
                                    width=1, tags=(tag,))
            cv.create_text((x0 + x1) / 2, (top + bot) / 2, text="MY CALL" if on else "GUESS",
                           font=fm(8), fill=INK if on else INK3, tags=(tag,))
            cv.create_text((x0 + x1) / 2, h - 48, text=str(i + 1), font=fm(9),
                           fill=RED if on else INK2, tags=(tag,))
            cv.tag_bind(tag, "<Button-1>", lambda e, idx=i: self._pick(idx))
            cv.configure(cursor="hand2")
        cv.create_line(0, h - 64, w, h - 64, fill=RULE)

    def _pick(self, i):
        self.guess = i
        self._draw_guess(self.cv2)
        self.btn_run.configure(state="normal")
        self.s2_hint.configure(text="Face %d is your call" % (i + 1))

    def _draw_chart(self, cv, counts, n, tol, called):
        cv.delete("all")
        w, h = self._geom(cv)
        e = core.expected(n)
        rows = core.judge(counts, n, tol)
        scale = max(max(counts) * 1.10, e * 1.30)
        base = h - 54
        plot_h = base - 30
        colw = w / 6.0

        cv.create_line(0, base, w, base, fill=RULE)
        ye = base - e / scale * plot_h
        cv.create_line(0, ye, w, ye, fill=INK2, dash=(3, 3))

        for i, (face, c, gap, rel, out) in enumerate(rows):
            cx = colw * (i + 0.5)
            bw = min(colw * 0.54, 76)
            bh = c / scale * plot_h
            cv.create_rectangle(cx - bw / 2, base - bh, cx + bw / 2, base,
                                fill=RED if out else INK, outline="")
            ty = base - bh - 12
            tw = 10 * len(str(c)) + 8
            cv.create_rectangle(cx - tw / 2, ty - 10, cx + tw / 2, ty + 10,
                                fill=PAPER, outline="")
            cv.create_text(cx, ty, text=str(c), font=fm(9), fill=INK)
            cv.create_text(cx, base + 16, text=str(face), font=fm(9),
                           fill=RED if (called is not None and called == i) else INK2)
            gap_txt = ("+" if gap >= 0 else "\u2212") + str(abs(int(round(gap))))
            cv.create_text(cx, base + 34, text=gap_txt, font=fm(7),
                           fill=RED if out else INK3)
            if called is not None and called == i:
                cv.create_line(cx - bw / 2, base, cx + bw / 2, base, fill=RED, width=2)

    # ================= Run =================
    def run_experiment(self):
        counts = core.simulate(self.weights, self.n)
        self.counts = counts
        self.ran = True
        self.called = self.guess
        self._draw_chart(self.cv2, counts, self.n, self.tol, self.guess)
        self.s2_expect.configure(text="EXPECTED %d EACH" % round(core.expected(self.n)))

        rows = core.judge(counts, self.n, self.tol)
        off = [r for r in rows if r[4]]
        if off:
            names = ", ".join("face %d (%s)" % (r[0], "high" if r[2] > 0 else "low") for r in off)
            self._show_verdict(self.s2_verdict, "Something is off",
                               names + ". The rule flags anything further than %d%% from %d."
                               % (round(self.tol * 100), round(core.expected(self.n))),
                               "off the rule", bad=True)
        else:
            self._show_verdict(self.s2_verdict, "Looks fair",
                               "Every face landed within %d%% of %d. With %d rolls, that is what "
                               "a fair die looks like."
                               % (round(self.tol * 100), round(core.expected(self.n)), self.n),
                               "no face off", bad=False)

        most = max(counts)
        if self.guess is not None:
            if counts[self.guess] == most:
                self.s2_hint.configure(text="Your call was right: face %d came up most."
                                       % (self.guess + 1))
            else:
                self.s2_hint.configure(text="Your call missed — face %d did not come up most."
                                       % (self.guess + 1))
        self.s2_lede.configure(text="You called face %d. %d rolls gave what you see below. "
                                    "The dashed line is what a fair die would average."
                                    % (self.guess + 1, self.n))
        self.btn_run.pack_forget()
        self.btn_tofiles.pack(side="left", before=self.s2_hint)

    # ================= Case cards =================
    def _paint_cards(self):
        for w in self.cards_host.winfo_children():
            w.destroy()
        self.card_cv.clear()
        for idx, key in enumerate("ABC"):
            self._build_card(self.cards_host, key, idx)

    def _build_card(self, host, key, col):
        f = self.case[key]
        st = self.file_state[key]
        card = tk.Frame(host, bg=PAPER, highlightthickness=1,
                        highlightbackground=RULE if not st["done"] else INK)
        card.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 7, 7 if col < 2 else 0))

        head = tk.Frame(card, bg=PAPER)
        head.pack(fill="x", padx=10, pady=(8, 6))
        tk.Label(head, text="FILE " + key, bg=PAPER, fg=INK, font=fm(9, "bold")).pack(side="left")
        tk.Label(head, text="%d ROLLS" % f["n"], bg=PAPER, fg=INK3, font=fm(7)).pack(side="right")
        hairline(card).pack(fill="x")

        body = tk.Frame(card, bg=PAPER)
        body.pack(fill="x", padx=8, pady=(4, 0))
        cv = tk.Canvas(body, bg=PAPER, highlightthickness=0, height=140)
        cv.pack(fill="x")
        cv.bind("<Configure>", lambda e, k=key: self._draw_card_chart(k))
        cv.bind("<Button-1>", lambda e, k=key: self._card_click(k, e))
        self.card_cv[key] = cv

        ask = tk.Label(card, bg=PAPER, fg=INK2, font=fb(8), justify="left", anchor="w",
                       wraplength=250, height=2)
        ask.pack(fill="x", padx=10, pady=(4, 4))
        if st["done"]:
            ask.configure(text="Verdict filed.")
        elif not st["verdict"]:
            ask.configure(text="Pick a verdict from the two buttons.")
        elif len(st["picks"]) < 2:
            ask.configure(text="Now tap the two bars that support your verdict.")
        else:
            ask.configure(text="Two bars picked. Submit when you're ready.")

        actions = tk.Frame(card, bg=PAPER)
        actions.pack(fill="x", padx=10, pady=(0, 8))
        for c in range(2):
            actions.grid_columnconfigure(c, weight=1, uniform="act")

        if not st["done"]:
            for j, (label, val) in enumerate((("FAIR", "fair"), ("LOADED", "loaded"))):
                on = st["verdict"] == val
                b = tk.Button(actions, text=label, relief="flat", bd=0, highlightthickness=1,
                              highlightbackground=INK if on else RULE,
                              bg=INK if on else PAPER, fg=PAPER if on else INK2,
                              activebackground=INK, activeforeground=PAPER,
                              font=fm(8), padx=4, pady=6,
                              cursor="hand2" if not st["verdict"] else "arrow",
                              state="normal" if not st["verdict"] else "disabled",
                              disabledforeground=PAPER if on else INK3,
                              command=lambda k=key, v=val: self._set_verdict(k, v))
                b.grid(row=0, column=j, sticky="ew", padx=(0 if j == 0 else 3, 0))
            if st["verdict"]:
                sub = tk.Button(card, text="SUBMIT VERDICT", relief="flat", bd=0,
                                highlightthickness=1, highlightbackground=RULE,
                                bg=PAPER, fg=INK, font=fm(8), pady=6,
                                cursor="hand2" if len(st["picks"]) == 2 else "arrow",
                                state="normal" if len(st["picks"]) == 2 else "disabled",
                                disabledforeground=INK3,
                                command=lambda k=key: self._submit(k))
                sub.pack(fill="x", padx=10, pady=(0, 8))
        else:
            ok = st["correct"]
            res = tk.Frame(card, bg=PANEL if ok else RED_BG)
            res.pack(fill="x")
            tk.Label(res, text=("Correct · %s" % ("loaded" if st["verdict"] == "loaded" else "fair")),
                     bg=res["bg"], fg=INK, font=fd(9, "bold"), anchor="w").pack(
                fill="x", padx=10, pady=(7, 2))
            tk.Label(res, text=self.CASE_WHY[key], bg=res["bg"], fg=INK2, font=fb(8),
                     justify="left", anchor="w", wraplength=240).pack(fill="x", padx=10, pady=(0, 8))

    CASE_WHY = {
        "A": "Nothing sits far from 50. The biggest gap is 14%, well inside the rule.",
        "B": "Face 6 came up 146 times — almost three times the expected 50. The other faces are "
             "low because one face took their share.",
        "C": "Every face looks normal except face 4: only 23 times. The clue was a short bar, "
             "not a tall one.",
    }

    def _set_verdict(self, key, val):
        self.file_state[key]["verdict"] = val
        self._paint_cards()

    def _draw_card_chart(self, key):
        """Six-bar card chart; click a bar to use it as evidence"""
        cv = self.card_cv.get(key)
        if cv is None:
            return
        f = self.case[key]
        st = self.file_state[key]
        cv.delete("all")
        cv.update_idletasks()
        w = max(cv.winfo_width(), 140)
        h = max(cv.winfo_height(), 100)
        e = core.expected(f["n"])
        counts = f["counts"]
        scale = max(max(counts) * 1.12, e * 1.34)
        colw = w / 6.0
        base = h - 24
        plot = base - 20
        picking = bool(st["verdict"]) and not st["done"]
        cv.configure(cursor="hand2" if picking else "arrow")

        ye = base - e / scale * plot
        cv.create_line(0, ye, w, ye, fill=INK2, dash=(2, 3))
        cv.create_line(0, base, w, base, fill=RULE)

        for i, c in enumerate(counts):
            cx = colw * (i + 0.5)
            picked = i in st["picks"]
            off = st["done"] and abs((c - e) / e) > self.tol
            if picked:
                cv.create_rectangle(colw * i + 1, 2, colw * (i + 1) - 1, base,
                                    fill=YELLOW_BG, outline="")
            bw = colw * 0.56
            bh = c / scale * plot
            cv.create_rectangle(cx - bw / 2, base - bh, cx + bw / 2, base,
                                fill=RED if off else INK, outline="")
            ty = base - bh - 10
            tw = 8 * len(str(c)) + 8
            cv.create_rectangle(cx - tw / 2, ty - 9, cx + tw / 2, ty + 9,
                                fill=YELLOW_BG if picked else PAPER, outline="")
            cv.create_text(cx, ty, text=str(c), font=fm(8), fill=RED if off else INK)
            cv.create_text(cx, base + 13, text=str(i + 1), font=fm(8),
                           fill=RED if picked else INK3)

    def _card_click(self, key, ev):
        st = self.file_state[key]
        if not st["verdict"] or st["done"]:
            return
        cv = self.card_cv.get(key)
        if cv is None:
            return
        w = cv.winfo_width()
        if w <= 1:
            return
        i = max(0, min(5, int(ev.x / (w / 6.0))))
        if i in st["picks"]:
            st["picks"].remove(i)
        elif len(st["picks"]) < 2:
            st["picks"].append(i)
        self._paint_cards()

    def _submit(self, key):
        st = self.file_state[key]
        if len(st["picks"]) != 2:
            return
        st["correct"] = (st["verdict"] == "loaded") == self.case[key]["loaded"]
        st["done"] = True
        self.files_done += 1
        self.s3_hint.configure(text="%d of 3 judged" % self.files_done)
        self.btn_seal.configure(state="normal" if self.files_done == 3 else "disabled")
        self._paint_cards()

    # ================= Stage four =================
    def _paint_stage4(self):
        d = self.case["D"]
        self.cv4.update_idletasks()
        self._draw_chart(self.cv4, d["counts"], d["n"], self.tol, None)
        self.s4_expect.configure(text="EXPECTED %d EACH" % round(core.expected(d["n"])))
        rows = core.judge(d["counts"], d["n"], self.tol)
        off = [r for r in rows if r[4]]
        if off:
            worst = max(off, key=lambda r: abs(r[3]))
            self._show_verdict(
                self.s4_verdict, "Your rule says: loaded",
                "Face %d came up %d times against an expected %d — %d%% too %s. "
                "And yet this die is fair."
                % (worst[0], worst[1], round(core.expected(d["n"])),
                   round(abs(worst[3]) * 100), "many" if worst[2] > 0 else "few"),
                "condemned", bad=True)
        else:
            self._show_verdict(self.s4_verdict, "Your rule says: fair",
                               "With %d rolls, nothing fell outside %d%%."
                               % (d["n"], round(self.tol * 100)), "cleared", bad=False)

    def reroll(self):
        if self.rerolled:
            return
        self.rerolled = True
        was_bad = any(r[4] for r in core.judge(self.case["D"]["counts"], self.case["D"]["n"], self.tol))
        prev_n = self.case["D"]["n"]
        self.case["D"] = {"counts": core.simulate([1] * 6, 300), "n": 300, "loaded": False}
        self.btn_reroll.configure(state="disabled", bg=PANEL, fg=INK3)
        self.s4_hint.configure(text="Same fair die. 300 rolls now.")
        self.prev_lbl.configure(
            text="With %d rolls your rule said %s. Now look at the same die with more rolls."
                 % (prev_n, "loaded" if was_bad else "fair"))
        self.prev_lbl.pack(anchor="w", pady=(12, 0), before=self.s4_verdict["holder"])
        self._paint_stage4()
        self.twist_box.pack(fill="x", anchor="w")
        self.after(30, self._sync_scroll)

    def answer(self, key):
        if self.twist_answered:
            return
        self.twist_answered = True
        right = (key == "evidence")
        for k, (row, lab, tag) in self.opts.items():
            if k == "evidence":
                row.configure(highlightbackground=INK, highlightthickness=2)
                tag.configure(text="THE ANSWER", fg=INK)
            elif k == key:
                row.configure(highlightbackground=RED, highlightthickness=2)
                tag.configure(text="NOT THIS", fg=RED)
            else:
                row.configure(highlightbackground=RULE)
            for w in (row, lab, tag):
                w.unbind("<Button-1>")
        self._show_verdict(
            self.twist_feedback, "Right" if right else "Not quite",
            "With only sixty rolls, a fair die can still look loaded. Keep the die, keep the "
            "rule — give it 300 rolls and the verdict flips back to fair." if right else
            "The die is the same, and the rule is the same. What changed was how many rolls "
            "the rule had to work with.",
            "filed" if right else "think again", bad=not right)
        self.closing.pack(fill="x", anchor="w", pady=(6, 0))
        self.after(30, self._sync_scroll)


def main():
    app = DiceDetective()
    app.mainloop()


if __name__ == "__main__":
    main()
