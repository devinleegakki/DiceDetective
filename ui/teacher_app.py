# -*- coding: utf-8 -*-
"""Dice Detective teacher console (Tkinter, standard library only)."""
import csv
import io
import os
import random
import subprocess
import sys
import threading
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, messagebox

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TEACHER = os.path.join(ROOT, "teacher")
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, ROOT)
import dice_core as core  # noqa: E402

PAPER, PANEL, INK, INK2, INK3, RULE, RED, YELLOW_BG = "#F2F4F1", "#E9EDE8", "#14232B", "#445560", "#7B8890", "#C3CDC6", "#A8321F", "#F6EBC0"
FONTS = {}

def pick_fonts():
    fam = set(tkfont.families())
    FONTS.update(display="Bahnschrift" if "Bahnschrift" in fam else "Segoe UI", mono="Consolas" if "Consolas" in fam else "Courier New", body="Segoe UI" if "Segoe UI" in fam else "Arial")
def ft(n, w="normal"): return (FONTS["display"], max(7, int(n * 1.16)), w)
def fm(n, w="normal"): return (FONTS["mono"], max(7, int(n * 1.16)), w)
def fb(n, w="normal"): return (FONTS["body"], max(7, int(n * 1.16)), w)
def line(p, color=RULE): return tk.Frame(p, height=1, bg=color)
def button(p, text, cmd, primary=False):
    return tk.Button(p, text=text, command=cmd, bg=INK if primary else PANEL, fg=PAPER if primary else INK2, activebackground="#20343E" if primary else "#DCE2DC", activeforeground=PAPER if primary else INK, relief="flat", bd=0, highlightthickness=0, font=fb(10, "bold" if primary else "normal"), padx=14, pady=7, cursor="hand2")

class TeacherApp(tk.Tk):
    PAGES = [("EXPERIMENT", "Dice Experiment"), ("MYSTERY FILES", "Mystery Files"), ("VERIFY", "Project Verification"), ("EVIDENCE", "Tolerance & False Alarms"), ("TEACHER NOTES", "Teacher Reference")]
    PRESETS = {"fair": ([1, 1, 1, 1, 1, 1], "Fair die"), "loaded": ([1, 1, 1, 1, 1, 5], "Loaded 6"), "rare": ([1, 1, 1, .35, 1, 1], "Rare 4")}
    CASES = [("mystery_A.csv", [1,1,1,1,1,1], 300, 2026, "Fair die"), ("mystery_B.csv", [1,1,1,1,1,5], 300, 7, "Face 6 weighted 5"), ("mystery_C.csv", [1,1,1,.35,1,1], 300, 11, "Face 4 weighted 0.35"), ("mystery_D.csv", [1,1,1,1,1,1], 60, 3, "Fair die, small sample")]
    def __init__(self):
        super().__init__(); pick_fonts(); self.title("Dice Detective — teacher console"); self.geometry("1220x820"); self.minsize(980, 650); self.configure(bg=PAPER)
        self.pages = {}; self._build_shell(); self._build_experiment(); self._build_mystery(); self._build_verify(); self._build_evidence(); self._build_notes(); self.show(0)
    def _build_shell(self):
        top=tk.Frame(self,bg=PAPER); top.pack(fill="x",padx=28,pady=(18,10)); tk.Label(top,text="DICE DETECTIVE",bg=PAPER,fg=INK,font=ft(18,"bold")).pack(side="left"); tk.Label(top,text="TEACHER CONSOLE  ·  EXPERIMENT & EVIDENCE",bg=PAPER,fg=INK3,font=fm(8)).pack(side="left",padx=16); tk.Label(top,text="P6  ·  40 MIN",bg=PAPER,fg=INK2,font=fm(8)).pack(side="right"); line(self,INK).pack(fill="x")
        body=tk.Frame(self,bg=PAPER); body.pack(fill="both",expand=True,padx=28,pady=(12,20)); body.grid_columnconfigure(1,weight=1); body.grid_rowconfigure(0,weight=1)
        rail=tk.Frame(body,bg=PAPER,width=230); rail.grid(row=0,column=0,sticky="ns"); rail.grid_propagate(False); tk.Label(rail,text="TEACHER TOOLS",bg=PAPER,fg=RED,font=fm(8)).pack(anchor="w",pady=(4,12)); self.nav=[]
        for i,(en,cn) in enumerate(self.PAGES):
            b=tk.Button(rail,text=en+"\n"+cn,anchor="w",justify="left",command=lambda i=i:self.show(i),bg=PAPER,fg=INK2,activebackground=PANEL,activeforeground=INK,relief="flat",bd=0,font=fb(10),padx=12,pady=9); b.pack(fill="x",pady=2); self.nav.append(b)
        tk.Label(rail,text="Scripts remain available in teacher/; this console uses the same core rules.",bg=PAPER,fg=INK3,font=fb(8),justify="left",wraplength=200).pack(anchor="w",pady=(30,0)); line(body).grid(row=0,column=0,sticky="ns",padx=(230,24))
        host=tk.Frame(body,bg=PAPER); host.grid(row=0,column=1,sticky="nsew"); host.grid_columnconfigure(0,weight=1); host.grid_rowconfigure(0,weight=1); self.host=host
    def page(self,i,title,sub):
        p=tk.Frame(self.host,bg=PAPER); p.grid(row=0,column=0,sticky="nsew"); p.grid_columnconfigure(0,weight=1); p.grid_rowconfigure(2,weight=1); self.pages[i]=p; tk.Label(p,text="STAGE %02d"%(i+1),bg=PAPER,fg=RED,font=fm(8)).grid(row=0,column=0,sticky="w"); tk.Label(p,text=title,bg=PAPER,fg=INK,font=ft(23,"bold")).grid(row=1,column=0,sticky="w",pady=(5,14)); return p
    def show(self,i):
        self.pages[i].tkraise()
        for j,b in enumerate(self.nav): b.configure(bg=INK if j==i else PAPER,fg=PAPER if j==i else INK2)
    def _build_experiment(self):
        p=self.page(0,"Run a dice experiment","teacher/dice_lab_full.py · same judge rule, visualized"); wrap=tk.Frame(p,bg=PAPER); wrap.grid(row=2,column=0,sticky="nsew"); wrap.grid_columnconfigure(1,weight=1); wrap.grid_rowconfigure(1,weight=1)
        controls=tk.Frame(wrap,bg=PANEL,padx=16,pady=14); controls.grid(row=0,column=0,rowspan=2,sticky="ns",padx=(0,18)); tk.Label(controls,text="PRESET",bg=PANEL,fg=INK3,font=fm(8)).pack(anchor="w"); self.mode=tk.StringVar(value="fair"); ttk.Combobox(controls,textvariable=self.mode,values=list(self.PRESETS),state="readonly",width=15).pack(anchor="w",pady=(4,14)); tk.Label(controls,text="ROLLS",bg=PANEL,fg=INK3,font=fm(8)).pack(anchor="w"); self.nvar=tk.IntVar(value=300); tk.Spinbox(controls,from_=1,to=10000,textvariable=self.nvar,width=17,font=fm(10)).pack(anchor="w",pady=(4,14)); tk.Label(controls,text="WEIGHTS",bg=PANEL,fg=INK3,font=fm(8)).pack(anchor="w"); self.weightvars=[]
        for i in range(6):
            v=tk.DoubleVar(value=1); self.weightvars.append(v); row=tk.Frame(controls,bg=PANEL); row.pack(anchor="w",pady=2); tk.Label(row,text=str(i+1),bg=PANEL,fg=INK2,font=fm(9),width=2).pack(side="left"); tk.Entry(row,textvariable=v,width=8,font=fm(9)).pack(side="left")
        button(controls,"Run experiment",self.run_experiment,True).pack(anchor="w",pady=(18,4)); button(controls,"Load preset",self.load_preset).pack(anchor="w")
        self.exp_status=tk.Label(p,text="Choose a preset or edit weights, then run.",bg=PAPER,fg=INK3,font=fm(9)); self.exp_status.grid(row=0,column=0,sticky="e"); self.exp_cv=tk.Canvas(wrap,bg=PAPER,highlightthickness=0,height=360); self.exp_cv.grid(row=1,column=1,sticky="nsew"); self.exp_result=tk.Text(wrap,height=8,bg=PANEL,fg=INK,font=fm(9),relief="flat",padx=12,pady=10); self.exp_result.grid(row=2,column=0,columnspan=2,sticky="ew",pady=(12,0)); wrap.grid_rowconfigure(1,weight=1)
    def load_preset(self):
        w,_=self.PRESETS[self.mode.get()]
        for v,x in zip(self.weightvars,w): v.set(x)
    def run_experiment(self):
        try: w=[max(0,float(v.get())) for v in self.weightvars]; n=max(1,int(self.nvar.get())); counts=core.simulate(w,n); rows=core.judge(counts,n,.4); self._chart(self.exp_cv,counts,n,rows); high=[r[0] for r in rows if r[4] and r[3]>0]; low=[r[0] for r in rows if r[4] and r[3]<0]; verdict="Loaded die" if high or low else "Looks fair"; self.exp_result.delete("1.0","end"); self.exp_result.insert("end",f"Weights: {w}    Rolls: {n}    Expected: {n/6:.1f} each\n\nVerdict:{verdict}\nHigh faces: {high or 'none'}\nLow faces: {low or 'none'}\nRule: a face is flagged when it differs from expected by more than 40%.") ; self.exp_status.configure(text="Complete · %s"%self.PRESETS.get(self.mode.get(),('', 'Custom'))[1])
        except Exception as e: messagebox.showerror("Experiment error",str(e))
    def _chart(self,cv,counts,n,rows):
        cv.delete("all"); cv.update_idletasks(); w=max(500,cv.winfo_width()); h=max(250,cv.winfo_height()); base=h-42; top=25; mx=max(max(counts),n/6)*1.3; col=w/6
        ey=base-(n/6)/mx*(base-top); cv.create_line(20,ey,w-20,ey,fill=INK2,dash=(3,3)); cv.create_text(25,ey-10,text="expected %.1f"%(n/6),anchor="w",fill=INK2,font=fm(8))
        for i,c in enumerate(counts):
            bh=c/mx*(base-top); off=rows[i][4]; x=col*(i+.5); cv.create_rectangle(x-col*.27,base-bh,x+col*.27,base,fill=RED if off else INK,outline=""); cv.create_text(x,base-bh-12,text=str(c),fill=RED if off else INK,font=fm(9)); cv.create_text(x,base+15,text=str(i+1),fill=INK3,font=fm(9))
    def _build_mystery(self):
        p=self.page(1,"Prepare the mystery files","teacher/make_mystery.py · reproducible classroom data"); top=tk.Frame(p,bg=PAPER); top.grid(row=2,column=0,sticky="nsew"); top.grid_columnconfigure(0,weight=1); top.grid_rowconfigure(1,weight=1); button(top,"Generate all four CSV files",self.generate_cases,True).grid(row=0,column=0,sticky="w"); self.case_status=tk.Label(top,text="Files are written to data/ using fixed seeds.",bg=PAPER,fg=INK3,font=fm(9)); self.case_status.grid(row=0,column=0,sticky="e"); self.case_text=tk.Text(top,bg=PANEL,fg=INK,font=fm(9),relief="flat",padx=14,pady=12); self.case_text.grid(row=1,column=0,sticky="nsew",pady=(14,0)); self.inspect_cases()
    def inspect_cases(self):
        self.case_text.delete("1.0","end")
        for name,w,n,seed,note in self.CASES:
            path=os.path.join(DATA,name); counts=[0]*6
            try:
                with open(path,encoding="utf-8-sig") as f:
                    for row in list(csv.reader(f))[1:]:
                        if row and row[0].strip() in "123456": counts[int(row[0])-1]+=1
                nn=sum(counts)
            except Exception: nn=n; counts=core.simulate(w,n,random.Random(seed))
            flags=[i+1 for i,c in enumerate(counts) if abs(c-nn/6)>nn/6*.4]
            self.case_text.insert("end",f"{name:<16} {note:<20} n={nn:<3} seed={seed:<4} counts={counts}  flags={flags or 'none'}\n")
    def generate_cases(self):
        try:
            os.makedirs(DATA,exist_ok=True)
            for name,w,n,seed,_ in self.CASES:
                rolls=random.Random(seed).choices([1,2,3,4,5,6],weights=w,k=n)
                with open(os.path.join(DATA,name),"w",newline="",encoding="utf-8-sig") as f: csv.writer(f).writerows([["face"]]+[[r] for r in rolls])
            self.case_status.configure(text="Generated 4 CSV files"); self.inspect_cases()
        except Exception as e: messagebox.showerror("Generate error",str(e))
    def _build_verify(self):
        p=self.page(2,"Verify the teaching package","teacher/verify.py · run every classroom check"); box=tk.Frame(p,bg=PAPER); box.grid(row=2,column=0,sticky="nsew"); box.grid_columnconfigure(0,weight=1); box.grid_rowconfigure(1,weight=1); acts=tk.Frame(box,bg=PAPER); acts.grid(row=0,column=0,sticky="ew"); button(acts,"Run verification",self.verify,True).pack(side="left"); button(acts,"Save report",self.save_verify).pack(side="left",padx=8); self.verify_status=tk.Label(acts,text="Not run",bg=PAPER,fg=INK3,font=fm(9)); self.verify_status.pack(side="right"); self.verify_text=tk.Text(box,bg=PANEL,fg=INK,font=fm(9),relief="flat",padx=14,pady=12); self.verify_text.grid(row=1,column=0,sticky="nsew",pady=(14,0))
    def verify(self):
        try:
            r=subprocess.run([sys.executable,os.path.join(TEACHER,"verify.py")],cwd=TEACHER,capture_output=True,text=True,encoding="utf-8",env=dict(os.environ,PYTHONIOENCODING="utf-8")); out=r.stdout or r.stderr; self.verify_text.delete("1.0","end"); self.verify_text.insert("end",out); self.verify_status.configure(text="PASS" if r.returncode==0 else "FAILED",fg=INK if r.returncode==0 else RED); self.last_verify=out
        except Exception as e: self.verify_text.insert("end",str(e)); self.verify_status.configure(text="FAILED",fg=RED)
    def save_verify(self):
        out=getattr(self,"last_verify",self.verify_text.get("1.0","end")); path=os.path.join(TEACHER,"_verify_result.txt"); open(path,"w",encoding="utf-8").write(out); self.verify_status.configure(text="Saved: _verify_result.txt")
    def _build_evidence(self):
        p=self.page(3,"Measure the evidence","teacher/tolerance_test.py + false_alarm_curve.py"); box=tk.Frame(p,bg=PAPER); box.grid(row=2,column=0,sticky="nsew"); box.grid_columnconfigure(0,weight=1); box.grid_rowconfigure(2,weight=1); controls=tk.Frame(box,bg=PANEL,padx=12,pady=10); controls.grid(row=0,column=0,sticky="ew"); self.trials=tk.IntVar(value=400); self.tolvar=tk.DoubleVar(value=.4); tk.Label(controls,text="TRIALS",bg=PANEL,fg=INK3,font=fm(8)).pack(side="left"); tk.Spinbox(controls,from_=20,to=5000,textvariable=self.trials,width=7).pack(side="left",padx=(5,18)); tk.Label(controls,text="TOL",bg=PANEL,fg=INK3,font=fm(8)).pack(side="left"); tk.Entry(controls,textvariable=self.tolvar,width=7).pack(side="left",padx=5); button(controls,"Run analysis",self.run_analysis,True).pack(side="left",padx=14); button(controls,"Tolerance matrix",self.run_tolerance).pack(side="left"); self.evidence_cv=tk.Canvas(box,bg=PAPER,height=260,highlightthickness=0); self.evidence_cv.grid(row=1,column=0,sticky="ew",pady=12); self.evidence_text=tk.Text(box,bg=PANEL,fg=INK,font=fm(9),relief="flat",padx=12,pady=10); self.evidence_text.grid(row=2,column=0,sticky="nsew")
    def run_analysis(self):
        trials=max(1,int(self.trials.get())); tol=float(self.tolvar.get()); rng=random.Random(7); vals=[]
        for n in (30,60,120,300,600):
            hit=sum(any(x[4] for x in core.judge(core.simulate([1]*6,n,rng),n,tol)) for _ in range(trials)); vals.append((n,hit/trials))
        self.evidence_cv.delete("all"); self.evidence_cv.update_idletasks(); w=max(520,self.evidence_cv.winfo_width()); base=225; top=20; mx=max(v for _,v in vals) or 1; col=w/5
        for i,(n,v) in enumerate(vals):
            x=col*(i+.5); bh=v/mx*(base-top); self.evidence_cv.create_rectangle(x-30,base-bh,x+30,base,fill=RED if n<120 else INK,outline=""); self.evidence_cv.create_text(x,base-bh-12,text="%.1f%%"%(v*100),font=fm(8),fill=INK); self.evidence_cv.create_text(x,base+15,text=str(n),font=fm(8),fill=INK3)
        self.evidence_text.delete("1.0","end"); self.evidence_text.insert("end","Fair-die false alarm rate (fixed seed=7)\n\n"+"\n".join(f"N={n:<3}  {v:.1%}  {'█'*round(v*40)}" for n,v in vals)+f"\n\nTolerance={tol:.0%}，Trials per cell={trials}。More rolls make the rule more reliable.")
    def run_tolerance(self):
        trials=max(1,int(self.trials.get())); cases=[("Fair die",[1]*6),("Face 6 weighted 5",[1,1,1,1,1,5]),("Rare face 4",[1,1,1,.35,1,1])]; rows=[]; rng=random.Random(7)
        for name,w in cases:
            vals=[]
            for n,tol in ((300,.30),(300,.40),(60,.40)):
                hit=sum(any(x[4] for x in core.judge(core.simulate(w,n,rng),n,tol)) for _ in range(trials)); vals.append(hit/trials)
            rows.append((name,vals))
        self.evidence_cv.delete("all"); self.evidence_text.delete("1.0","end"); self.evidence_text.insert("end","Tolerance matrix (teacher/tolerance_test.py)\n\nScenario                  N=300 / 30%   N=300 / 40%   N=60 / 40%\n"+"\n".join(f"{name:<20} {a:>10.1%}      {b:>10.1%}      {c:>9.1%}" for name,(a,b,c) in rows)+f"\n\nTrials per cell={trials}。A wider tolerance reduces false alarms; small samples can still mislead.")
    def _build_notes(self):
        p=self.page(4,"Teacher reference","teacher_notes.md · answers.md · saved outputs"); box=tk.Frame(p,bg=PAPER); box.grid(row=2,column=0,sticky="nsew"); box.grid_columnconfigure(0,weight=1); box.grid_rowconfigure(1,weight=1); self.doc=tk.Text(box,bg=PANEL,fg=INK,font=fb(10),wrap="word",relief="flat",padx=16,pady=14); self.doc.grid(row=1,column=0,sticky="nsew"); bar=tk.Frame(box,bg=PAPER); bar.grid(row=0,column=0,sticky="w",pady=(0,8)); self.docname=tk.StringVar(value="teacher_notes.md"); ttk.Combobox(bar,textvariable=self.docname,values=["teacher_notes.md","answers.md","verify_output.txt","tolerance_output.txt"],state="readonly",width=22).pack(side="left"); button(bar,"Open",self.open_doc).pack(side="left",padx=8); self.open_doc()
    def open_doc(self):
        path=os.path.join(TEACHER,self.docname.get()); self.doc.delete("1.0","end")
        try: self.doc.insert("end",open(path,encoding="utf-8").read())
        except Exception as e: self.doc.insert("end","Unable to read file: "+str(e))

def main(): TeacherApp().mainloop()
if __name__ == "__main__": main()
