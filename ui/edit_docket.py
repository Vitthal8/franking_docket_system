"""
Edit Docket — opens as a Toplevel window from the Docket List.
Pre-fills all fields from the existing docket and calls update_docket().
"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import date

from config.gst_rules import GSTRules
from services.gst_calculator import GSTCalculator


class EditDocketWindow(ctk.CTkToplevel):

    def __init__(self, parent, main_window, docket):
        super().__init__(parent)
        self.main_window = main_window
        self.docket = docket

        self.title(f"✏ Edit Docket — {docket.docket_number}")
        self.geometry("1200x820")
        self.grab_set()   # modal

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.article_rows = []
        self._updating = False
        self.credit_before_entry = None
        self.credit_after_label  = None

        self._build()
        self._prefill()

    # ── Build UI ──────────────────────────────────────────────────────────────
    def _build(self):
        self.scroll = ctk.CTkScrollableFrame(self)
        self.scroll.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.scroll.grid_columnconfigure(0, weight=1)
        r = 0

        # Title
        ctk.CTkLabel(
            self.scroll,
            text=f"✏  Editing Docket: {self.docket.docket_number}",
            font=ctk.CTkFont(size=18, weight="bold"), text_color="#c62828",
        ).grid(row=r, column=0, padx=20, pady=(14, 4), sticky="w"); r += 1

        ctk.CTkLabel(
            self.scroll,
            text="⚠  Editing will recalculate all meter values for this and later dockets on this machine.",
            font=ctk.CTkFont(size=11), text_color="#e65100",
        ).grid(row=r, column=0, padx=20, pady=(0, 8), sticky="w"); r += 1

        # ── Date + Customer ───────────────────────────────────────────────────
        top = ctk.CTkFrame(self.scroll)
        top.grid(row=r, column=0, sticky="ew", padx=20, pady=4); r += 1

        ctk.CTkLabel(top, text="Docket Date:", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.date_entry = ctk.CTkEntry(top, width=140)
        self.date_entry.grid(row=0, column=1, padx=6, pady=10)

        ctk.CTkLabel(top, text="Customer:", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=2, padx=(16, 6), pady=10, sticky="w")
        customers = self.main_window.customer_repo.get_all(active_only=False)
        c_opts = [f"{c.customer_id}: {c.customer_name}" for c in customers] or ["—"]
        self.customer_var = ctk.StringVar(value=c_opts[0])
        ctk.CTkOptionMenu(top, variable=self.customer_var, values=c_opts, width=260
                          ).grid(row=0, column=3, padx=6, pady=10)

        ctk.CTkLabel(top, text="Machine:", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=4, padx=(16, 6), pady=10, sticky="w")
        ctk.CTkLabel(
            top,
            text=f"{self.docket.machine.machine_code} — {self.docket.machine.machine_name}"
                 if self.docket.machine else "—",
            font=ctk.CTkFont(size=12), text_color="#1565c0",
        ).grid(row=0, column=5, padx=6, pady=10, sticky="w")

        # ── Credit meters ─────────────────────────────────────────────────────
        cred = ctk.CTkFrame(self.scroll)
        cred.grid(row=r, column=0, sticky="ew", padx=20, pady=4); r += 1

        ctk.CTkLabel(cred, text="Credit Before (₹):", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.credit_before_entry = ctk.CTkEntry(cred, width=160)
        self.credit_before_entry.grid(row=0, column=1, padx=6, pady=10)
        self.credit_before_entry.bind("<KeyRelease>", lambda _: self._recalc())

        ctk.CTkLabel(cred, text="Credit After (₹):", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=2, padx=(16, 6), pady=10, sticky="w")
        self.credit_after_label = ctk.CTkLabel(
            cred, text="0.00", width=160, anchor="center",
            font=ctk.CTkFont(size=13, weight="bold"), fg_color="#e8f5e9", corner_radius=6)
        self.credit_after_label.grid(row=0, column=3, padx=6, pady=10)

        self.franking_lbl = ctk.CTkLabel(
            cred, text="Franking Amount: ₹0.00",
            font=ctk.CTkFont(size=12, weight="bold"), text_color="#1b5e20")
        self.franking_lbl.grid(row=1, column=0, columnspan=6, padx=10, pady=(0, 6))

        # ── Articles ──────────────────────────────────────────────────────────
        ctk.CTkLabel(
            self.scroll, text="📦  Article Rows",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=r, column=0, padx=20, pady=(10, 2), sticky="w"); r += 1

        self.art_container = ctk.CTkFrame(self.scroll)
        self.art_container.grid(row=r, column=0, sticky="ew", padx=20, pady=4); r += 1

        for col, (h, w) in enumerate(zip(
            ["Rate (₹)", "Count", "Wt (g)", "Net Val", "Net Post", "Total GST", "Total (₹)", ""],
            [210, 80, 80, 100, 110, 100, 110, 50]
        )):
            ctk.CTkLabel(self.art_container, text=h,
                         font=ctk.CTkFont(weight="bold"), width=w
                         ).grid(row=0, column=col, padx=4, pady=6)

        ctk.CTkButton(
            self.scroll, text="➕  Add Article Row",
            command=self._add_row, height=32,
        ).grid(row=r, column=0, padx=20, pady=6, sticky="w"); r += 1

        # ── Totals ────────────────────────────────────────────────────────────
        tot = ctk.CTkFrame(self.scroll)
        tot.grid(row=r, column=0, sticky="ew", padx=20, pady=8); r += 1
        self.total_post_lbl  = ctk.CTkLabel(tot, text="Postage: ₹0.00")
        self.total_gst_lbl   = ctk.CTkLabel(tot, text="GST: ₹0.00")
        self.grand_total_lbl = ctk.CTkLabel(tot, text="Grand Total: ₹0.00",
                                             font=ctk.CTkFont(size=14, weight="bold"),
                                             text_color="#1b5e20")
        self.total_post_lbl.grid(row=0, column=0, padx=20, pady=8)
        self.total_gst_lbl.grid( row=0, column=1, padx=20, pady=8)
        self.grand_total_lbl.grid(row=0, column=2, padx=20, pady=8)

        # ── Actions ───────────────────────────────────────────────────────────
        act = ctk.CTkFrame(self.scroll)
        act.grid(row=r, column=0, padx=20, pady=10); r += 1
        ctk.CTkButton(act, text="💾  Save Changes", command=self._save,
                      height=40, width=160, fg_color="#2e7d32", hover_color="#1b5e20"
                      ).grid(row=0, column=0, padx=10)
        ctk.CTkButton(act, text="❌  Cancel", command=self.destroy,
                      height=40, width=120, fg_color="#c62828", hover_color="#b71c1c"
                      ).grid(row=0, column=1, padx=10)

    # ── Pre-fill from existing docket ────────────────────────────────────────
    def _prefill(self):
        # Date
        self.date_entry.insert(0, self.docket.docket_date.isoformat())

        # Customer
        cust_id = self.docket.customer_id
        customers = self.main_window.customer_repo.get_all(active_only=False)
        for c in customers:
            if c.customer_id == cust_id:
                self.customer_var.set(f"{c.customer_id}: {c.customer_name}")
                break

        # Credit before
        self.credit_before_entry.insert(0, f"{self.docket.credit_before:.2f}")

        # Articles — load from DB
        arts = self.main_window.docket_service.article_repo.get_by_docket(self.docket.docket_id)
        for a in arts:
            self._add_row(prefill_rate=a.article_rate, prefill_count=a.article_count,
                         prefill_weight=a.weight_grams)

        self._recalc()

    # ── Article rows ──────────────────────────────────────────────────────────
    @staticmethod
    def _parse_rate(text):
        return float(text.replace("₹","").replace("–"," ").split()[0])

    def _add_row(self, prefill_rate=None, prefill_count=1, prefill_weight=20):
        gr   = len(self.article_rows) + 1
        rates = GSTRules.get_available_rates()
        opts  = [f"₹{r:.2f} – {t}" for r, t in rates]
        rv    = ctk.StringVar(value=opts[0] if opts else "")

        if prefill_rate is not None:
            for r_val, _ in rates:
                if abs(r_val - prefill_rate) < 0.001:
                    rv.set(f"₹{r_val:.2f} – {dict(rates)[r_val]}")
                    break

        dd  = ctk.CTkOptionMenu(self.art_container, variable=rv, values=opts, width=210)
        dd.grid(row=gr, column=0, padx=4, pady=4)
        cnt = ctk.CTkEntry(self.art_container, width=80)
        cnt.insert(0, str(prefill_count)); cnt.grid(row=gr, column=1, padx=4, pady=4)
        wt  = ctk.CTkEntry(self.art_container, width=80)
        wt.insert(0, str(prefill_weight));  wt.grid(row=gr, column=2, padx=4, pady=4)

        nv = ctk.CTkLabel(self.art_container, text="₹0.00", width=100)
        np = ctk.CTkLabel(self.art_container, text="₹0.00", width=110)
        gl = ctk.CTkLabel(self.art_container, text="₹0.00", width=100)
        tl = ctk.CTkLabel(self.art_container, text="₹0.00", width=110, font=ctk.CTkFont(weight="bold"))
        nv.grid(row=gr,column=3,padx=4,pady=4); np.grid(row=gr,column=4,padx=4,pady=4)
        gl.grid(row=gr,column=5,padx=4,pady=4); tl.grid(row=gr,column=6,padx=4,pady=4)

        rd = dict(rate_var=rv, rate_dd=dd, count_e=cnt, weight_e=wt,
                  net_val_lbl=nv, net_post_lbl=np, gst_lbl=gl, total_lbl=tl)
        rem = ctk.CTkButton(self.art_container, text="✕", width=40,
                             fg_color="#c62828", hover_color="#b71c1c",
                             command=lambda r=rd: self._remove_row(r))
        rem.grid(row=gr, column=7, padx=4, pady=4)
        rd["rem_btn"] = rem
        self.article_rows.append(rd)

        cnt.bind("<KeyRelease>",  lambda _e, r=rd: self._calc_row(r))
        wt.bind("<KeyRelease>",   lambda _e, r=rd: self._calc_row(r))
        rv.trace_add("write",     lambda *_a, r=rd: self._calc_row(r))
        self._calc_row(rd)

    def _remove_row(self, rd):
        if len(self.article_rows) <= 1:
            messagebox.showwarning("Warning", "At least one article row required."); return
        for w in rd.values():
            if hasattr(w, "destroy"):
                try: w.destroy()
                except: pass
        self.article_rows.remove(rd)
        self._calc_totals()

    def _calc_row(self, rd):
        try:
            c = GSTCalculator.calculate_article_gst(
                self._parse_rate(rd["rate_var"].get()),
                int(rd["count_e"].get() or 0), int(rd["weight_e"].get() or 0))
            if int(rd["count_e"].get() or 0) <= 0: raise ValueError
            rd["net_val_lbl"].configure(text=f"₹{c['net_value']:,.2f}")
            rd["net_post_lbl"].configure(text=f"₹{c['net_postage']:,.2f}")
            rd["gst_lbl"].configure(text=f"₹{c['total_gst']:,.2f}")
            rd["total_lbl"].configure(text=f"₹{c['total_value']:,.2f}")
        except:
            for k in ("net_val_lbl","net_post_lbl","gst_lbl","total_lbl"):
                rd[k].configure(text="₹0.00")
        self._calc_totals()

    def _grand_total(self):
        total = 0.0
        for rd in self.article_rows:
            try:
                count = int(rd["count_e"].get() or 0)
                if count <= 0: continue
                c = GSTCalculator.calculate_article_gst(
                    self._parse_rate(rd["rate_var"].get()),
                    count, int(rd["weight_e"].get() or 0))
                total += c["total_value"]
            except: pass
        return total

    def _calc_totals(self):
        tp = tg = gt = 0.0
        for rd in self.article_rows:
            try:
                count = int(rd["count_e"].get() or 0)
                if count <= 0: continue
                c = GSTCalculator.calculate_article_gst(
                    self._parse_rate(rd["rate_var"].get()),
                    count, int(rd["weight_e"].get() or 0))
                tp += c["net_postage"]; tg += c["total_gst"]; gt += c["total_value"]
            except: continue
        self.total_post_lbl.configure(text=f"Postage: ₹{tp:,.2f}")
        self.total_gst_lbl.configure(text=f"GST: ₹{tg:,.2f}")
        self.grand_total_lbl.configure(text=f"Grand Total: ₹{gt:,.2f}")
        self._recalc()

    def _recalc(self):
        if self.credit_before_entry is None: return
        try:
            cb = float(self.credit_before_entry.get() or 0)
            gt = self._grand_total()
            ca = round(cb - gt, 2)
            self.credit_after_label.configure(text=f"{ca:,.2f}")
            color = "#1b5e20" if ca >= 0 else "#c62828"
            self.franking_lbl.configure(text=f"Franking Amount: ₹{gt:,.2f}", text_color=color)
        except: pass

    # ── Save ──────────────────────────────────────────────────────────────────
    def _save(self):
        try:
            cust_sel = self.customer_var.get()
            customer_id = int(cust_sel.split(":")[0].strip())

            try:
                cb = float(self.credit_before_entry.get())
                docket_date = date.fromisoformat(self.date_entry.get().strip())
            except ValueError as ex:
                messagebox.showerror("Validation Error", str(ex)); return

            gt = self._grand_total()
            ca = round(cb - gt, 2)

            if ca < 0 and not messagebox.askyesno(
                "Warning", f"Credit After is ₹{ca:,.2f} (negative). Proceed?"): return

            article_data = []
            for i, rd in enumerate(self.article_rows, 1):
                try:
                    rate   = self._parse_rate(rd["rate_var"].get())
                    count  = int(rd["count_e"].get())
                    weight = int(rd["weight_e"].get())
                    if count <= 0:
                        messagebox.showerror("Error", f"Row {i}: Count must be > 0"); return
                    article_data.append({"rate": rate, "count": count, "weight": weight})
                except ValueError as ex:
                    messagebox.showerror("Error", f"Row {i}: {ex}"); return

            if not article_data:
                messagebox.showerror("Error", "Add at least one article."); return

            ok, msg, updated = self.main_window.docket_service.update_docket(
                docket_id=self.docket.docket_id,
                customer_id=customer_id,
                credit_before=cb,
                credit_after=ca,
                article_data=article_data,
                docket_date=docket_date,
            )

            if ok:
                self.main_window.refresh_daily_count()
                if messagebox.askyesno("✅ Updated", f"{msg}\n\nReprint PDF?"):
                    self.main_window.view_docket(updated.docket_id)
                self.destroy()
            else:
                messagebox.showerror("Update Failed", msg)

        except Exception as ex:
            messagebox.showerror("Error", str(ex))
            import traceback; traceback.print_exc()
