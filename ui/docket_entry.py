"""
Docket Entry Form
- Credit Before: auto-filled from machine's stored credit_before_franking (= last docket's final balance)
- Credit After:  read-only label, auto-calculated = Credit Before − Grand Total
- Per-row meter tracking: done entirely inside docket_service.create_docket()
- Machine update: done entirely inside docket_service — NO duplicate calls here
"""

import customtkinter as ctk
from datetime import date
from tkinter import messagebox
from typing import List, Dict

from config.gst_rules import GSTRules
from services.gst_calculator import GSTCalculator


class DocketEntryForm(ctk.CTkFrame):

    def __init__(self, parent, main_window):
        super().__init__(parent)
        self.main_window = main_window
        self.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.article_rows: List[Dict] = []
        self._machines_cache: Dict[int, object] = {}
        self._updating = False

        # guards — set to None before widgets created
        self.total_postage_label   = None
        self.total_gst_label       = None
        self.grand_total_label     = None
        self.franking_amount_label = None
        self.credit_before_entry   = None
        self.credit_after_label    = None   # read-only display
        self.articles_container    = None
        self._mach_labels: Dict[str, ctk.CTkLabel] = {}

        self.scroll = ctk.CTkScrollableFrame(self)
        self.scroll.grid(row=0, column=0, sticky="nsew")
        self.scroll.grid_columnconfigure(0, weight=1)

        self._build_form()

    # ─────────────────────────────────────────────────────────────────────────
    def _build_form(self):
        r = 0

        # Title
        ctk.CTkLabel(
            self.scroll, text="📝  New Franking Docket",
            font=ctk.CTkFont(size=22, weight="bold"),
        ).grid(row=r, column=0, padx=20, pady=(20, 10)); r += 1

        # ── Docket Date ───────────────────────────────────────────────────────
        drow = ctk.CTkFrame(self.scroll)
        drow.grid(row=r, column=0, sticky="ew", padx=20, pady=(0, 4)); r += 1

        ctk.CTkLabel(drow, text="📅  Docket Date:",
                     font=ctk.CTkFont(size=13, weight="bold"), text_color="#1565c0",
                     ).grid(row=0, column=0, padx=12, pady=10, sticky="w")
        self.date_entry = ctk.CTkEntry(drow, width=150, placeholder_text="YYYY-MM-DD")
        self.date_entry.insert(0, date.today().isoformat())
        self.date_entry.grid(row=0, column=1, padx=6, pady=10)
        ctk.CTkLabel(drow, text="(editable for back-dating)",
                     font=ctk.CTkFont(size=10), text_color="gray"
                     ).grid(row=0, column=2, padx=4)
        ctk.CTkButton(drow, text="Today", width=70,
                      fg_color="#607d8b", hover_color="#455a64",
                      command=lambda: [self.date_entry.delete(0,"end"),
                                       self.date_entry.insert(0, date.today().isoformat())]
                      ).grid(row=0, column=3, padx=8)

        # ── Customer & Machine ────────────────────────────────────────────────
        sel = ctk.CTkFrame(self.scroll)
        sel.grid(row=r, column=0, sticky="ew", padx=20, pady=6); r += 1
        sel.grid_columnconfigure((1, 3), weight=1)

        ctk.CTkLabel(sel, text="Customer:", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        customers = self.main_window.customer_repo.get_all()
        c_opts = [f"{c.customer_id}: {c.customer_name}" for c in customers] \
                 or ["No customers – add one first"]
        self.customer_var = ctk.StringVar(value=c_opts[0])
        ctk.CTkOptionMenu(sel, variable=self.customer_var,
                          values=c_opts, width=280
                          ).grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(sel, text="Machine:", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=2, padx=10, pady=10, sticky="w")
        machines = self.main_window.machine_repo.get_all()
        for m in machines:
            self._machines_cache[m.machine_id] = m
        m_opts = [f"{m.machine_id}: {m.machine_code} – {m.machine_name}"
                  for m in machines] or ["No machines – add one first"]
        self.machine_var = ctk.StringVar(value=m_opts[0])
        ctk.CTkOptionMenu(
            sel, variable=self.machine_var, values=m_opts, width=300,
            command=self._on_machine_change,
        ).grid(row=0, column=3, padx=10, pady=10, sticky="ew")

        # ── Machine Details Panel ─────────────────────────────────────────────
        ctk.CTkLabel(
            self.scroll, text="🖨️  Selected Machine Details",
            font=ctk.CTkFont(size=13, weight="bold"), text_color="#1565c0",
        ).grid(row=r, column=0, padx=20, pady=(10, 0), sticky="w"); r += 1

        mif = ctk.CTkFrame(self.scroll, fg_color="#e3f2fd", corner_radius=8)
        mif.grid(row=r, column=0, sticky="ew", padx=20, pady=(0, 6)); r += 1
        mif.grid_columnconfigure((1, 3, 5), weight=1)

        # Fields shown in the panel
        panel_fields = [
            (0, 0, 1, "machine_id",            "Machine ID"),
            (0, 2, 3, "location",              "Location"),
            (0, 4, 5, "licensee_name",         "Licensee"),
            (1, 0, 1, "license_id",            "Licence ID"),
            (1, 2, 3, "window_ticket_count",   "Window Tickets"),
            (1, 4, 5, "last_docket_store",     "Last Docket"),
            (2, 0, 1, "credit_meter_before",   "CM Before (last)"),
            (2, 2, 3, "credit_meter_after",    "CM After (last)"),
            (2, 4, 5, "current_credit",        "Current Credit (₹)"),
            (3, 0, 1, "ascending_meter",       "Ascending Meter"),
            (3, 2, 3, "dispatch_count",        "Total Dispatches"),
        ]
        for frow, fcl, fcv, key, lbl_text in panel_fields:
            ctk.CTkLabel(
                mif, text=lbl_text + ":",
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="#0d47a1", anchor="w",
            ).grid(row=frow, column=fcl, padx=(10, 2), pady=4, sticky="w")
            lbl = ctk.CTkLabel(mif, text="—",
                               font=ctk.CTkFont(size=10), anchor="w",
                               fg_color="#ffffff", corner_radius=4)
            lbl.grid(row=frow, column=fcv, padx=(2, 10), pady=4, sticky="ew")
            self._mach_labels[key] = lbl

        # ── Credit Meters ─────────────────────────────────────────────────────
        ctk.CTkLabel(
            self.scroll, text="💳  Credit Meter Readings",
            font=ctk.CTkFont(size=13, weight="bold"), text_color="#1565c0",
        ).grid(row=r, column=0, padx=20, pady=(10, 0), sticky="w"); r += 1

        cred = ctk.CTkFrame(self.scroll)
        cred.grid(row=r, column=0, sticky="ew", padx=20, pady=4); r += 1

        # Credit Before (editable, auto-filled)
        ctk.CTkLabel(cred, text="Credit Before (₹):",
                     font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.credit_before_entry = ctk.CTkEntry(cred, width=180)
        self.credit_before_entry.insert(0, "0.00")
        self.credit_before_entry.grid(row=0, column=1, padx=6, pady=10)
        ctk.CTkLabel(cred, text="⚡ auto-filled from machine",
                     font=ctk.CTkFont(size=10), text_color="#1565c0"
                     ).grid(row=0, column=2, padx=4)
        self.credit_before_entry.bind("<KeyRelease>", lambda _e: self._recalc())

        # Credit After (READ-ONLY label, auto-calculated)
        ctk.CTkLabel(cred, text="Credit After (₹):",
                     font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=3, padx=10, pady=10, sticky="w")
        self.credit_after_label = ctk.CTkLabel(
            cred, text="0.00",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#e8f5e9", corner_radius=6,
            width=180, anchor="center")
        self.credit_after_label.grid(row=0, column=4, padx=6, pady=10)
        ctk.CTkLabel(cred, text="⚡ auto-calculated",
                     font=ctk.CTkFont(size=10), text_color="#2e7d32"
                     ).grid(row=0, column=5, padx=4)

        # Franking Amount
        self.franking_amount_label = ctk.CTkLabel(
            cred, text="Franking Amount: ₹0.00",
            font=ctk.CTkFont(size=13, weight="bold"), text_color="#1b5e20")
        self.franking_amount_label.grid(row=1, column=0, columnspan=6, padx=10, pady=(0, 8))

        # ── Article Section ───────────────────────────────────────────────────
        ctk.CTkLabel(
            self.scroll, text="📦  Article Details",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=r, column=0, padx=20, pady=(14, 4), sticky="w"); r += 1

        self.articles_container = ctk.CTkFrame(self.scroll)
        self.articles_container.grid(row=r, column=0, sticky="ew", padx=20, pady=4); r += 1

        for col, (h, w) in enumerate(zip(
            ["Rate (₹)", "Count", "Wt (g)", "Net Value",
             "Net Postage", "Total GST", "Total (₹)", ""],
            [210, 80, 80, 100, 110, 100, 110, 50]
        )):
            ctk.CTkLabel(self.articles_container, text=h,
                         font=ctk.CTkFont(weight="bold"), width=w
                         ).grid(row=0, column=col, padx=4, pady=6)

        ctk.CTkButton(
            self.scroll, text="➕  Add Article Row",
            command=self._add_row, height=34,
        ).grid(row=r, column=0, padx=20, pady=8, sticky="w"); r += 1

        # ── Totals ────────────────────────────────────────────────────────────
        tot = ctk.CTkFrame(self.scroll)
        tot.grid(row=r, column=0, sticky="ew", padx=20, pady=12); r += 1

        self.total_postage_label = ctk.CTkLabel(
            tot, text="Total Postage: ₹0.00", font=ctk.CTkFont(size=13))
        self.total_postage_label.grid(row=0, column=0, padx=24, pady=8)

        self.total_gst_label = ctk.CTkLabel(
            tot, text="Total GST: ₹0.00", font=ctk.CTkFont(size=13))
        self.total_gst_label.grid(row=0, column=1, padx=24, pady=8)

        self.grand_total_label = ctk.CTkLabel(
            tot, text="Grand Total: ₹0.00",
            font=ctk.CTkFont(size=15, weight="bold"), text_color="#1b5e20")
        self.grand_total_label.grid(row=0, column=2, padx=24, pady=8)

        # ── Actions ───────────────────────────────────────────────────────────
        act = ctk.CTkFrame(self.scroll)
        act.grid(row=r, column=0, padx=20, pady=14); r += 1

        ctk.CTkButton(
            act, text="💾  Save Docket", command=self._save,
            height=40, width=160, fg_color="#2e7d32", hover_color="#1b5e20",
        ).grid(row=0, column=0, padx=10)

        ctk.CTkButton(
            act, text="🔄  Clear Form", command=self._clear,
            height=40, width=160, fg_color="#e65100", hover_color="#bf360c",
        ).grid(row=0, column=1, padx=10)

        # seed first row + trigger machine panel
        self._add_row()
        self._on_machine_change(self.machine_var.get())

    # ─────────────────────────────────────────────────────────────────────────
    # Machine selection → auto-fill credit before from machine's current balance
    # ─────────────────────────────────────────────────────────────────────────
    def _on_machine_change(self, selection: str):
        try:
            mid = int(selection.split(":")[0].strip())
        except (ValueError, IndexError):
            return

        m = self._machines_cache.get(mid)
        if m is None:
            m = self.main_window.machine_repo.get_by_id(mid)
            if m:
                self._machines_cache[mid] = m
        if m is None:
            return

        def _s(key, text):
            if key in self._mach_labels:
                self._mach_labels[key].configure(text=str(text) if text else "—")

        _s("machine_id",          m.machine_id)
        _s("location",            m.location or "—")
        _s("licensee_name",       m.licensee_name)
        _s("license_id",          m.license_id)
        _s("window_ticket_count", m.window_ticket_count)
        _s("last_docket_store",   m.last_docket_store or "—")
        _s("credit_meter_before", f"{m.credit_meter_before:,.2f}")
        _s("credit_meter_after",  f"{m.credit_meter_after:,.2f}")
        # "Current Credit" = credit_before_franking (updated after every docket to last cm_after)
        _s("current_credit",      f"₹ {m.credit_before_franking:,.2f}")
        _s("ascending_meter",     f"{m.ascending_meter:,.2f}")
        _s("dispatch_count",      m.dispatch_count)

        # ⚡ Auto-fill Credit Before from machine's current balance
        if self.credit_before_entry is not None:
            self._updating = True
            self.credit_before_entry.delete(0, "end")
            self.credit_before_entry.insert(0, f"{m.credit_before_franking:.2f}")
            self._updating = False
            self._recalc()

    # ─────────────────────────────────────────────────────────────────────────
    # Live credit_after = credit_before − grand_total
    # ─────────────────────────────────────────────────────────────────────────
    def _recalc(self):
        if self._updating: return
        if self.credit_before_entry is None or self.credit_after_label is None: return
        try:
            cb  = float(self.credit_before_entry.get() or 0)
            gt  = self._grand_total()
            ca  = round(cb - gt, 2)
            self.credit_after_label.configure(text=f"{ca:,.2f}")
            color = "#1b5e20" if ca >= 0 else "#c62828"
            self.franking_amount_label.configure(
                text=f"Franking Amount: ₹{gt:,.2f}", text_color=color)
        except ValueError:
            pass

    def _grand_total(self) -> float:
        total = 0.0
        for rd in self.article_rows:
            try:
                count = int(rd["count_e"].get() or 0)
                if count <= 0: continue
                c = GSTCalculator.calculate_article_gst(
                    self._parse_rate(rd["rate_var"].get()),
                    count, int(rd["weight_e"].get() or 0))
                total += c["total_value"]
            except Exception:
                pass
        return total

    # ─────────────────────────────────────────────────────────────────────────
    # Article rows
    # ─────────────────────────────────────────────────────────────────────────
    @staticmethod
    def _parse_rate(text: str) -> float:
        return float(text.replace("₹", "").replace("–", " ").split()[0])

    def _add_row(self):
        gr   = len(self.article_rows) + 1
        rates = GSTRules.get_available_rates()
        opts  = [f"₹{r:.2f} – {t}" for r, t in rates]
        rv    = ctk.StringVar(value=opts[0] if opts else "")

        rd_dd = ctk.CTkOptionMenu(self.articles_container,
                                   variable=rv, values=opts, width=210)
        rd_dd.grid(row=gr, column=0, padx=4, pady=4)

        cnt = ctk.CTkEntry(self.articles_container, width=80)
        cnt.insert(0, "1"); cnt.grid(row=gr, column=1, padx=4, pady=4)

        wt = ctk.CTkEntry(self.articles_container, width=80)
        wt.insert(0, "20"); wt.grid(row=gr, column=2, padx=4, pady=4)

        nv  = ctk.CTkLabel(self.articles_container, text="₹0.00", width=100)
        np  = ctk.CTkLabel(self.articles_container, text="₹0.00", width=110)
        gl  = ctk.CTkLabel(self.articles_container, text="₹0.00", width=100)
        tl  = ctk.CTkLabel(self.articles_container, text="₹0.00", width=110,
                            font=ctk.CTkFont(weight="bold"))
        nv.grid(row=gr, column=3, padx=4, pady=4)
        np.grid(row=gr, column=4, padx=4, pady=4)
        gl.grid(row=gr, column=5, padx=4, pady=4)
        tl.grid(row=gr, column=6, padx=4, pady=4)

        rd = dict(rate_var=rv, rate_dd=rd_dd, count_e=cnt, weight_e=wt,
                  net_val_lbl=nv, net_post_lbl=np, gst_lbl=gl, total_lbl=tl)

        rem = ctk.CTkButton(
            self.articles_container, text="✕", width=40,
            fg_color="#c62828", hover_color="#b71c1c",
            command=lambda r=rd: self._remove_row(r))
        rem.grid(row=gr, column=7, padx=4, pady=4)
        rd["rem_btn"] = rem

        self.article_rows.append(rd)
        cnt.bind("<KeyRelease>",  lambda _e, r=rd: self._calc_row(r))
        wt.bind("<KeyRelease>",   lambda _e, r=rd: self._calc_row(r))
        rv.trace_add("write",     lambda *_a, r=rd: self._calc_row(r))
        self._calc_row(rd)

    def _remove_row(self, rd: Dict):
        if len(self.article_rows) <= 1:
            messagebox.showwarning("Warning", "At least one article row required."); return
        for w in rd.values():
            if hasattr(w, "destroy"):
                try: w.destroy()
                except Exception: pass
        self.article_rows.remove(rd)
        self._calc_totals()

    def _calc_row(self, rd: Dict):
        try:
            c = GSTCalculator.calculate_article_gst(
                self._parse_rate(rd["rate_var"].get()),
                int(rd["count_e"].get() or 0),
                int(rd["weight_e"].get() or 0))
            if int(rd["count_e"].get() or 0) <= 0: raise ValueError
            rd["net_val_lbl"].configure(text=f"₹{c['net_value']:,.2f}")
            rd["net_post_lbl"].configure(text=f"₹{c['net_postage']:,.2f}")
            rd["gst_lbl"].configure(text=f"₹{c['total_gst']:,.2f}")
            rd["total_lbl"].configure(text=f"₹{c['total_value']:,.2f}")
        except Exception:
            for k in ("net_val_lbl","net_post_lbl","gst_lbl","total_lbl"):
                rd[k].configure(text="₹0.00")
        self._calc_totals()

    def _calc_totals(self):
        if None in (self.total_postage_label, self.total_gst_label, self.grand_total_label): return
        tp = tg = gt = 0.0
        for rd in self.article_rows:
            try:
                count = int(rd["count_e"].get() or 0)
                if count <= 0: continue
                c = GSTCalculator.calculate_article_gst(
                    self._parse_rate(rd["rate_var"].get()),
                    count, int(rd["weight_e"].get() or 0))
                tp += c["net_postage"]; tg += c["total_gst"]; gt += c["total_value"]
            except Exception: continue
        self.total_postage_label.configure(text=f"Total Postage: ₹{tp:,.2f}")
        self.total_gst_label.configure(text=f"Total GST: ₹{tg:,.2f}")
        self.grand_total_label.configure(text=f"Grand Total: ₹{gt:,.2f}")
        self._recalc()

    # ─────────────────────────────────────────────────────────────────────────
    # Save
    # ─────────────────────────────────────────────────────────────────────────
    def _save(self):
        try:
            ct = self.customer_var.get()
            mt = self.machine_var.get()
            if "No customers" in ct:
                messagebox.showerror("Error", "Please add a customer first."); return
            if "No machines" in mt:
                messagebox.showerror("Error", "Please add a machine first."); return

            customer_id = int(ct.split(":")[0].strip())
            machine_id  = int(mt.split(":")[0].strip())

            try:
                cb = float(self.credit_before_entry.get())
            except ValueError:
                messagebox.showerror("Error", "Credit Before must be a valid number."); return

            gt = self._grand_total()
            ca = round(cb - gt, 2)

            if ca < 0:
                if not messagebox.askyesno("Warning",
                    f"Credit After (₹{ca:,.2f}) is negative!\nProceed anyway?"):
                    return

            article_data = []
            for i, rd in enumerate(self.article_rows, 1):
                try:
                    rate   = self._parse_rate(rd["rate_var"].get())
                    count  = int(rd["count_e"].get())
                    weight = int(rd["weight_e"].get())
                    if count <= 0:
                        messagebox.showerror("Error", f"Row {i}: Count must be > 0."); return
                    if weight < 0:
                        messagebox.showerror("Error", f"Row {i}: Weight cannot be negative."); return
                    article_data.append({"rate": rate, "count": count, "weight": weight})
                except ValueError as ex:
                    messagebox.showerror("Error", f"Row {i}: {ex}"); return

            if not article_data:
                messagebox.showerror("Error", "Please add at least one article."); return

            # Parse docket date
            try:
                from datetime import date as date_cls
                docket_date = date_cls.fromisoformat(self.date_entry.get().strip())
            except ValueError:
                messagebox.showerror("Error", "Docket date must be YYYY-MM-DD format."); return

            # ── docket_service handles ALL meter calculations and machine update ──
            success, message, docket = self.main_window.docket_service.create_docket(
                customer_id=customer_id, machine_id=machine_id,
                credit_before=cb, credit_after=ca,
                article_data=article_data, docket_date=docket_date)

            if success:
                self.main_window.refresh_daily_count()
                if messagebox.askyesno(
                    "✅ Docket Saved",
                    f"{message}\n"
                    f"Docket No: {docket.docket_number}\n"
                    f"Grand Total: ₹{docket.grand_total:,.2f}\n"
                    f"Credit Before: ₹{cb:,.2f}   Credit After: ₹{ca:,.2f}\n\n"
                    f"Print PDF?",
                ):
                    self.main_window.view_docket(docket.docket_id)
                self._clear()
            else:
                messagebox.showerror("Save Failed", message)

        except Exception as ex:
            messagebox.showerror("Unexpected Error", str(ex))
            import traceback; traceback.print_exc()

    # ─────────────────────────────────────────────────────────────────────────
    # Clear
    # ─────────────────────────────────────────────────────────────────────────
    def _clear(self):
        while len(self.article_rows) > 1:
            self._remove_row(self.article_rows[-1])
        if self.article_rows:
            rd = self.article_rows[0]
            for e, v in [(rd["count_e"], "1"), (rd["weight_e"], "20")]:
                e.delete(0, "end"); e.insert(0, v)

        # Reload machine cache (gets updated balances from DB)
        self._machines_cache.clear()
        for m in self.main_window.machine_repo.get_all():
            self._machines_cache[m.machine_id] = m

        # Reset date to today
        self.date_entry.delete(0, 'end')
        self.date_entry.insert(0, date.today().isoformat())

        # Re-trigger auto-fill with fresh machine data
        self._on_machine_change(self.machine_var.get())

    # keep old name aliases so other code still works
    def create_form(self):  pass
    def add_article_row(self): self._add_row()
    def save_docket(self): self._save()
    def clear_form(self): self._clear()
