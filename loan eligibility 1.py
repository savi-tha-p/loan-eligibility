import tkinter as tk
from tkinter import ttk, messagebox
import math

# ─────────────────────────────────────────────
#  COLOR PALETTE & FONTS
# ─────────────────────────────────────────────
BG        = "#0D1117"
PANEL     = "#161B22"
CARD      = "#1C2230"
ACCENT    = "#00D4AA"
ACCENT2   = "#0099FF"
WARN      = "#FF6B6B"
TEXT      = "#E6EDF3"
MUTED     = "#8B949E"
BORDER    = "#30363D"
SUCCESS   = "#3FB950"

FONT_TITLE  = ("Georgia", 22, "bold")
FONT_SUB    = ("Georgia", 11, "italic")
FONT_LABEL  = ("Courier New", 10, "bold")
FONT_INPUT  = ("Courier New", 11)
FONT_RESULT = ("Georgia", 13, "bold")
FONT_SMALL  = ("Courier New", 9)
FONT_BTN    = ("Courier New", 11, "bold")


# ─────────────────────────────────────────────
#  ELIGIBILITY ENGINE
# ─────────────────────────────────────────────
def calculate_eligibility(data):
    score       = 0
    reasons     = []
    deductions  = []

    # 1. Credit Score (max 35 pts)
    cs = data["credit_score"]
    if cs >= 750:
        score += 35; reasons.append(("✔ Excellent credit score", SUCCESS))
    elif cs >= 700:
        score += 28; reasons.append(("✔ Good credit score", SUCCESS))
    elif cs >= 650:
        score += 18; reasons.append(("◈ Fair credit score", ACCENT))
    elif cs >= 600:
        score += 8;  deductions.append(("✘ Low credit score (≥650 preferred)", WARN))
    else:
        deductions.append(("✘ Very low credit score (<600)", WARN))

    # 2. Annual Income (max 25 pts)
    inc = data["annual_income"]
    if inc >= 1_200_000:
        score += 25; reasons.append(("✔ High annual income", SUCCESS))
    elif inc >= 600_000:
        score += 20; reasons.append(("✔ Adequate annual income", SUCCESS))
    elif inc >= 300_000:
        score += 12; reasons.append(("◈ Moderate annual income", ACCENT))
    elif inc >= 150_000:
        score += 5;  deductions.append(("✘ Income may be insufficient", WARN))
    else:
        deductions.append(("✘ Income too low for this loan", WARN))

    # 3. Debt-to-Income Ratio (max 20 pts)
    dti = (data["monthly_debt"] * 12) / max(inc, 1) * 100
    if dti <= 20:
        score += 20; reasons.append(("✔ Excellent debt-to-income ratio", SUCCESS))
    elif dti <= 36:
        score += 14; reasons.append(("✔ Healthy debt-to-income ratio", SUCCESS))
    elif dti <= 43:
        score += 7;  deductions.append(("◈ High debt-to-income ratio", ACCENT))
    else:
        deductions.append(("✘ DTI exceeds safe limits (>43%)", WARN))

    # 4. Employment (max 10 pts)
    emp = data["employment_years"]
    if emp >= 5:
        score += 10; reasons.append(("✔ Stable employment (5+ yrs)", SUCCESS))
    elif emp >= 2:
        score += 7;  reasons.append(("◈ Employment ≥2 yrs", ACCENT))
    elif emp >= 1:
        score += 4;  deductions.append(("◈ Employment <2 yrs", ACCENT))
    else:
        deductions.append(("✘ Less than 1 year employed", WARN))

    # 5. Loan-to-Value Ratio (max 10 pts)
    ltv = data["loan_amount"] / max(data["property_value"], 1) * 100
    if ltv <= 60:
        score += 10; reasons.append(("✔ Low loan-to-value ratio", SUCCESS))
    elif ltv <= 80:
        score += 7;  reasons.append(("✔ Acceptable LTV ratio", SUCCESS))
    elif ltv <= 90:
        score += 3;  deductions.append(("◈ High LTV (>80%)", ACCENT))
    else:
        deductions.append(("✘ Very high LTV (>90%) — risky", WARN))

    # ── Decision ──────────────────────────────
    if score >= 75:
        verdict = "APPROVED"
        color   = SUCCESS
        msg     = "Congratulations! You are highly eligible for this loan."
    elif score >= 55:
        verdict = "CONDITIONALLY APPROVED"
        color   = ACCENT
        msg     = "You may qualify, subject to lender review."
    elif score >= 35:
        verdict = "UNDER REVIEW"
        color   = "#FFA500"
        msg     = "Additional documentation or a co-signer may be required."
    else:
        verdict = "NOT ELIGIBLE"
        color   = WARN
        msg     = "You do not currently meet the minimum criteria."

    # Suggested max loan
    max_loan = min(
        data["annual_income"] * 5,
        data["property_value"] * 0.85,
        data["loan_amount"] if score >= 55 else data["loan_amount"] * 0.6
    )

    # EMI calculation (monthly)
    r   = (data["interest_rate"] / 100) / 12
    n   = data["loan_term"] * 12
    emi = data["loan_amount"] * r * (1 + r)**n / ((1 + r)**n - 1) if r > 0 else data["loan_amount"] / n

    return {
        "score":   score,
        "verdict": verdict,
        "color":   color,
        "msg":     msg,
        "reasons": reasons,
        "deductions": deductions,
        "dti":     round(dti, 1),
        "ltv":     round(ltv, 1),
        "emi":     round(emi, 2),
        "max_loan": round(max_loan, 2),
    }


# ─────────────────────────────────────────────
#  HELPER WIDGETS
# ─────────────────────────────────────────────
def make_entry(parent, var, row, label_text, unit="", tip=""):
    lbl = tk.Label(parent, text=label_text, font=FONT_LABEL,
                   bg=CARD, fg=MUTED, anchor="w")
    lbl.grid(row=row*2, column=0, columnspan=2, sticky="w", padx=18, pady=(12, 2))

    frame = tk.Frame(parent, bg=BORDER, bd=0)
    frame.grid(row=row*2+1, column=0, columnspan=2, sticky="ew", padx=18, pady=(0, 4))

    if unit:
        u = tk.Label(frame, text=unit, font=FONT_LABEL, bg=PANEL, fg=ACCENT,
                     width=4, anchor="center")
        u.pack(side="left", ipadx=6, ipady=6)

    ent = tk.Entry(frame, textvariable=var, font=FONT_INPUT, bg=CARD,
                   fg=TEXT, insertbackground=ACCENT, relief="flat",
                   highlightthickness=1, highlightbackground=BORDER,
                   highlightcolor=ACCENT)
    ent.pack(side="left", fill="x", expand=True, ipady=7, padx=6)

    if tip:
        t = tk.Label(frame, text=tip, font=FONT_SMALL, bg=CARD, fg=MUTED)
        t.pack(side="right", padx=8)

    return ent


# ─────────────────────────────────────────────
#  MAIN APP
# ─────────────────────────────────────────────
class LoanApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Loan Eligibility Checker")
        self.configure(bg=BG)
        self.resizable(False, False)
        self._build_ui()
        self._center()

    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"+{(sw-w)//2}+{(sh-h)//2}")

    # ── Build UI ──────────────────────────────
    def _build_ui(self):
        # ── Header ────────────────────────────
        hdr = tk.Frame(self, bg=PANEL, pady=0)
        hdr.pack(fill="x")

        accent_bar = tk.Frame(hdr, bg=ACCENT, height=3)
        accent_bar.pack(fill="x")

        inner_hdr = tk.Frame(hdr, bg=PANEL)
        inner_hdr.pack(fill="x", padx=30, pady=18)

        tk.Label(inner_hdr, text="LOAN ELIGIBILITY", font=FONT_TITLE,
                 bg=PANEL, fg=TEXT).pack(anchor="w")
        tk.Label(inner_hdr, text="Intelligent Credit Assessment System",
                 font=FONT_SUB, bg=PANEL, fg=MUTED).pack(anchor="w")

        # ── Body ──────────────────────────────
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", padx=20, pady=16)

        left  = tk.Frame(body, bg=CARD, bd=0, highlightthickness=1,
                         highlightbackground=BORDER)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        left.columnconfigure(0, weight=1)

        right = tk.Frame(body, bg=CARD, bd=0, highlightthickness=1,
                         highlightbackground=BORDER)
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))
        right.columnconfigure(0, weight=1)

        # ── Section Labels ─────────────────────
        def sec(parent, text):
            f = tk.Frame(parent, bg=ACCENT, height=2)
            f.pack(fill="x")
            tk.Label(parent, text=text, font=("Courier New", 9, "bold"),
                     bg=PANEL, fg=ACCENT, anchor="w").pack(fill="x", padx=16, pady=6)

        # Left panel – applicant info
        self._build_left(left)
        # Right panel – loan details
        self._build_right(right)

        # ── Button ────────────────────────────
        btn_frame = tk.Frame(self, bg=BG)
        btn_frame.pack(pady=10)

        self.check_btn = tk.Button(
            btn_frame, text="  CHECK ELIGIBILITY  →",
            font=FONT_BTN, bg=ACCENT, fg="#000",
            activebackground=ACCENT2, activeforeground="#fff",
            relief="flat", cursor="hand2", bd=0,
            padx=24, pady=12,
            command=self._evaluate
        )
        self.check_btn.pack(side="left", padx=6)

        tk.Button(
            btn_frame, text="  RESET  ↺",
            font=FONT_BTN, bg=BORDER, fg=TEXT,
            activebackground=PANEL, activeforeground=ACCENT,
            relief="flat", cursor="hand2", bd=0,
            padx=20, pady=12,
            command=self._reset
        ).pack(side="left", padx=6)

        # ── Result panel ─────────────────────
        self.result_frame = tk.Frame(self, bg=BG)
        self.result_frame.pack(fill="x", padx=20, pady=(0, 18))

    # ── Left Panel ───────────────────────────
    def _build_left(self, parent):
        tk.Label(parent, text="APPLICANT PROFILE", font=("Courier New", 9, "bold"),
                 bg=PANEL, fg=ACCENT, anchor="w").pack(fill="x", padx=16, pady=(12, 2))
        tk.Frame(parent, bg=ACCENT, height=2).pack(fill="x")
        tk.Frame(parent, bg=CARD, height=6).pack(fill="x")

        self.credit_score    = tk.StringVar(value="720")
        self.annual_income   = tk.StringVar(value="800000")
        self.monthly_debt    = tk.StringVar(value="5000")
        self.employment_yrs  = tk.StringVar(value="4")

        fields = tk.Frame(parent, bg=CARD)
        fields.pack(fill="both", padx=0, pady=0)
        fields.columnconfigure(0, weight=1)

        make_entry(fields, self.credit_score,   0, "CREDIT SCORE",        tip="300–850")
        make_entry(fields, self.annual_income,  1, "ANNUAL INCOME (₹)",   unit="₹",   tip="e.g. 800000")
        make_entry(fields, self.monthly_debt,   2, "MONTHLY DEBT (₹)",    unit="₹",   tip="e.g. 5000")
        make_entry(fields, self.employment_yrs, 3, "YEARS EMPLOYED",       tip="years")
        tk.Frame(parent, bg=CARD, height=12).pack(fill="x")

    # ── Right Panel ──────────────────────────
    def _build_right(self, parent):
        tk.Label(parent, text="LOAN DETAILS", font=("Courier New", 9, "bold"),
                 bg=PANEL, fg=ACCENT2, anchor="w").pack(fill="x", padx=16, pady=(12, 2))
        tk.Frame(parent, bg=ACCENT2, height=2).pack(fill="x")
        tk.Frame(parent, bg=CARD, height=6).pack(fill="x")

        self.loan_amount     = tk.StringVar(value="2000000")
        self.property_value  = tk.StringVar(value="3000000")
        self.interest_rate   = tk.StringVar(value="8.5")
        self.loan_term       = tk.StringVar(value="20")

        # Loan type selector
        lf = tk.Frame(parent, bg=CARD)
        lf.pack(fill="x", padx=18, pady=(12, 2))
        tk.Label(lf, text="LOAN TYPE", font=FONT_LABEL, bg=CARD, fg=MUTED).pack(anchor="w")

        self.loan_type = tk.StringVar(value="Home Loan")
        types = ["Home Loan", "Personal Loan", "Car Loan", "Education Loan", "Business Loan"]
        combo_frame = tk.Frame(parent, bg=CARD)
        combo_frame.pack(fill="x", padx=18)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Dark.TCombobox",
                         fieldbackground=CARD, background=PANEL,
                         foreground=TEXT, selectbackground=ACCENT,
                         arrowcolor=ACCENT)
        cb = ttk.Combobox(combo_frame, textvariable=self.loan_type,
                          values=types, font=FONT_INPUT, state="readonly",
                          style="Dark.TCombobox")
        cb.pack(fill="x", ipady=5)

        fields = tk.Frame(parent, bg=CARD)
        fields.pack(fill="both", padx=0)
        fields.columnconfigure(0, weight=1)

        make_entry(fields, self.loan_amount,    0, "LOAN AMOUNT (₹)",     unit="₹")
        make_entry(fields, self.property_value, 1, "ASSET / PROPERTY VALUE (₹)", unit="₹")
        make_entry(fields, self.interest_rate,  2, "INTEREST RATE (%)",   unit="%",  tip="per annum")
        make_entry(fields, self.loan_term,      3, "LOAN TERM (YEARS)",              tip="years")
        tk.Frame(parent, bg=CARD, height=12).pack(fill="x")

    # ── Evaluate ─────────────────────────────
    def _evaluate(self):
        try:
            data = {
                "credit_score":    int(self.credit_score.get()),
                "annual_income":   float(self.annual_income.get()),
                "monthly_debt":    float(self.monthly_debt.get()),
                "employment_years":float(self.employment_yrs.get()),
                "loan_amount":     float(self.loan_amount.get()),
                "property_value":  float(self.property_value.get()),
                "interest_rate":   float(self.interest_rate.get()),
                "loan_term":       int(self.loan_term.get()),
                "loan_type":       self.loan_type.get(),
            }
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numeric values in all fields.")
            return

        if not (300 <= data["credit_score"] <= 850):
            messagebox.showerror("Input Error", "Credit score must be between 300 and 850.")
            return

        res = calculate_eligibility(data)
        self._show_result(data, res)

    # ── Show Result ───────────────────────────
    def _show_result(self, data, res):
        for w in self.result_frame.winfo_children():
            w.destroy()

        # ── Verdict banner ────────────────────
        banner = tk.Frame(self.result_frame, bg=res["color"], pady=0)
        banner.pack(fill="x", pady=(0, 10))

        tk.Label(banner, text=f"  {res['verdict']}",
                 font=("Georgia", 16, "bold"), bg=res["color"],
                 fg="#000" if res["color"] != WARN else "#fff").pack(side="left", padx=16, pady=12)

        score_lbl = tk.Label(banner,
                             text=f"Score: {res['score']}/100  ",
                             font=("Courier New", 13, "bold"),
                             bg=res["color"], fg="#000" if res["color"] != WARN else "#fff")
        score_lbl.pack(side="right", padx=16)

        # ── Sub message ───────────────────────
        tk.Label(self.result_frame, text=res["msg"], font=FONT_RESULT,
                 bg=BG, fg=TEXT, wraplength=780, justify="center").pack(pady=(0, 10))

        # ── Two-column detail ─────────────────
        detail = tk.Frame(self.result_frame, bg=BG)
        detail.pack(fill="x")
        detail.columnconfigure(0, weight=1)
        detail.columnconfigure(1, weight=1)

        # Factors panel
        fac = tk.Frame(detail, bg=CARD, bd=0, highlightthickness=1,
                       highlightbackground=BORDER)
        fac.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        tk.Label(fac, text="ELIGIBILITY FACTORS", font=("Courier New", 9, "bold"),
                 bg=PANEL, fg=ACCENT, anchor="w").pack(fill="x", padx=12, pady=(8, 2))
        tk.Frame(fac, bg=ACCENT, height=2).pack(fill="x")

        for text, color in res["reasons"] + res["deductions"]:
            tk.Label(fac, text=text, font=FONT_SMALL,
                     bg=CARD, fg=color, anchor="w").pack(anchor="w", padx=14, pady=3)
        tk.Frame(fac, bg=CARD, height=8).pack()

        # Metrics panel
        met = tk.Frame(detail, bg=CARD, bd=0, highlightthickness=1,
                       highlightbackground=BORDER)
        met.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        tk.Label(met, text="KEY METRICS", font=("Courier New", 9, "bold"),
                 bg=PANEL, fg=ACCENT2, anchor="w").pack(fill="x", padx=12, pady=(8, 2))
        tk.Frame(met, bg=ACCENT2, height=2).pack(fill="x")

        def metric(label, value, color=TEXT):
            row = tk.Frame(met, bg=CARD)
            row.pack(fill="x", padx=14, pady=4)
            tk.Label(row, text=label, font=FONT_SMALL, bg=CARD,
                     fg=MUTED, width=26, anchor="w").pack(side="left")
            tk.Label(row, text=value, font=("Courier New", 10, "bold"),
                     bg=CARD, fg=color, anchor="e").pack(side="right")

        metric("Loan Type",            data["loan_type"])
        metric("Requested Amount",     f"₹ {data['loan_amount']:,.0f}")
        metric("Suggested Max Loan",   f"₹ {res['max_loan']:,.0f}", ACCENT)
        metric("Monthly EMI (est.)",   f"₹ {res['emi']:,.2f}", ACCENT2)
        metric("Debt-to-Income Ratio", f"{res['dti']}%",
               SUCCESS if res["dti"] <= 36 else WARN)
        metric("Loan-to-Value Ratio",  f"{res['ltv']}%",
               SUCCESS if res["ltv"] <= 80 else WARN)
        metric("Eligibility Score",    f"{res['score']} / 100", res["color"])
        tk.Frame(met, bg=CARD, height=8).pack()

        # ── Score bar ─────────────────────────
        bar_frame = tk.Frame(self.result_frame, bg=CARD, bd=0,
                             highlightthickness=1, highlightbackground=BORDER)
        bar_frame.pack(fill="x", pady=(10, 0))

        tk.Label(bar_frame, text="ELIGIBILITY SCORE METER", font=("Courier New", 9, "bold"),
                 bg=PANEL, fg=TEXT, anchor="w").pack(fill="x", padx=12, pady=(8, 4))
        tk.Frame(bar_frame, bg=BORDER, height=1).pack(fill="x")

        canvas = tk.Canvas(bar_frame, height=28, bg=PANEL, highlightthickness=0)
        canvas.pack(fill="x", padx=14, pady=10)
        self.update_idletasks()
        W = canvas.winfo_width() or 720

        # Background track
        canvas.create_rectangle(0, 6, W, 22, fill=BORDER, outline="")
        # Filled portion
        fill_w = int(W * res["score"] / 100)
        color  = res["color"]
        canvas.create_rectangle(0, 6, fill_w, 22, fill=color, outline="")
        # Tick marks
        for pct in [35, 55, 75]:
            x = int(W * pct / 100)
            canvas.create_line(x, 2, x, 26, fill=BG, width=2)
            canvas.create_text(x, 0, text=str(pct), font=("Courier New", 7),
                                fill=MUTED, anchor="n")
        canvas.create_text(fill_w - 4, 14, text=f"{res['score']}",
                           font=("Courier New", 9, "bold"), fill="#000" if color != WARN else "#fff",
                           anchor="e")

    # ── Reset ─────────────────────────────────
    def _reset(self):
        self.credit_score.set("720")
        self.annual_income.set("800000")
        self.monthly_debt.set("5000")
        self.employment_yrs.set("4")
        self.loan_amount.set("2000000")
        self.property_value.set("3000000")
        self.interest_rate.set("8.5")
        self.loan_term.set("20")
        self.loan_type.set("Home Loan")
        for w in self.result_frame.winfo_children():
            w.destroy()


# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = LoanApp()
    app.mainloop()
