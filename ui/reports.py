"""
Reports Screen — date-range summary, machine breakdown, customer breakdown, CSV export
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
from datetime import date, timedelta
import csv
import os


class ReportsScreen(ctk.CTkFrame):

    def __init__(self, parent, main_window):
        super().__init__(parent)
        self.main_window = main_window
        self.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_ui()
        self._run_report()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Title
        ctk.CTkLabel(
            self, text="📊  Reports & Analytics",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=(14, 6), sticky="w")

        # ── Controls ─────────────────────────────────────────────────────────
        ctrl = ctk.CTkFrame(self)
        ctrl.grid(row=1, column=0, sticky="ew", padx=20, pady=4)

        ctk.CTkLabel(ctrl, text="From:", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=0, padx=(12, 2), pady=8)
        self.date_from = ctk.CTkEntry(ctrl, width=120, placeholder_text="YYYY-MM-DD")
        self.date_from.insert(0, date.today().replace(day=1).isoformat())
        self.date_from.grid(row=0, column=1, padx=4)

        ctk.CTkLabel(ctrl, text="To:", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=2, padx=(12, 2))
        self.date_to = ctk.CTkEntry(ctrl, width=120, placeholder_text="YYYY-MM-DD")
        self.date_to.insert(0, date.today().isoformat())
        self.date_to.grid(row=0, column=3, padx=4)

        # Machine filter
        ctk.CTkLabel(ctrl, text="Machine:", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=4, padx=(14, 2))
        machines = self.main_window.machine_repo.get_all(active_only=False)
        self._mach_map = {"All": None, **{m.machine_code: m.machine_id for m in machines}}
        m_opts = list(self._mach_map.keys())
        self.mach_var = ctk.StringVar(value="All")
        ctk.CTkOptionMenu(ctrl, variable=self.mach_var, values=m_opts, width=150
                          ).grid(row=0, column=5, padx=4)

        # Quick-date buttons
        for col, (txt, fn) in enumerate([
            ("📅 Today",    self._today),
            ("📅 This Week",self._week),
            ("📅 This Month",self._month),
            ("📅 All Time", self._all),
        ], start=6):
            ctk.CTkButton(ctrl, text=txt, command=fn, width=100,
                          fg_color="#607d8b", hover_color="#455a64"
                          ).grid(row=0, column=col, padx=4)

        ctk.CTkButton(ctrl, text="▶ Run Report", command=self._run_report,
                      width=120, fg_color="#2e7d32", hover_color="#1b5e20"
                      ).grid(row=0, column=10, padx=10)

        ctk.CTkButton(ctrl, text="💾 Export CSV", command=self._export_csv,
                      width=120, fg_color="#1565c0", hover_color="#0d47a1"
                      ).grid(row=0, column=11, padx=6)

        ctk.CTkButton(ctrl, text="🖨 Export PDF", command=self._export_pdf,
                      width=120, fg_color="#2e7d32", hover_color="#1b5e20"
                      ).grid(row=0, column=12, padx=6)

        # ── Tabs / Scroll area ────────────────────────────────────────────────
        self.scroll = ctk.CTkScrollableFrame(self)
        self.scroll.grid(row=2, column=0, sticky="nsew", padx=20, pady=(4, 14))
        self.scroll.grid_columnconfigure(0, weight=1)

    # ── Quick date helpers ────────────────────────────────────────────────────
    def _set(self, df, dt):
        self.date_from.delete(0, "end"); self.date_from.insert(0, df)
        self.date_to.delete(0, "end");   self.date_to.insert(0, dt)
        self._run_report()

    def _today(self):   t=date.today().isoformat(); self._set(t, t)
    def _week(self):
        t = date.today()
        self._set((t - timedelta(days=t.weekday())).isoformat(), t.isoformat())
    def _month(self):
        t = date.today()
        self._set(t.replace(day=1).isoformat(), t.isoformat())
    def _all(self):     self._set("2000-01-01", "2099-12-31")

    # ── Run report ────────────────────────────────────────────────────────────
    def _run_report(self):
        for w in self.scroll.winfo_children():
            w.destroy()

        df = self.date_from.get().strip() or "2000-01-01"
        dt = self.date_to.get().strip()   or "2099-12-31"
        sel = self.mach_var.get()
        mid = self._mach_map.get(sel)

        ds = self.main_window.docket_service

        summary = ds.get_range_summary(df, dt, machine_id=mid)
        machine_rows = ds.get_machine_summary(df, dt)
        customer_rows = ds.get_customer_range_summary(df, dt)
        daily_dockets = ds.search_dockets(date_from=df, date_to=dt,
                                          machine_id=mid, limit=500)

        r = 0

        # ── Period header ─────────────────────────────────────────────────────
        ctk.CTkLabel(
            self.scroll, text=f"Report Period:  {df}  →  {dt}",
            font=ctk.CTkFont(size=13, weight="bold"), text_color="#1565c0",
        ).grid(row=r, column=0, padx=12, pady=(10, 4), sticky="w"); r += 1

        # ── Overall summary card ──────────────────────────────────────────────
        r = self._summary_card(r, summary)

        # ── Day-by-day breakdown ──────────────────────────────────────────────
        r = self._daily_table(r, daily_dockets, df, dt, mid, ds)

        # ── Machine breakdown ─────────────────────────────────────────────────
        r = self._machine_table(r, machine_rows)

        # ── Customer breakdown ────────────────────────────────────────────────
        r = self._customer_table(r, customer_rows)

        self._last_export = {
            "df": df, "dt": dt, "summary": summary,
            "machine_rows": machine_rows, "customer_rows": customer_rows,
            "daily_dockets": daily_dockets,
        }

    # ── Card helpers ──────────────────────────────────────────────────────────
    def _hdr(self, row, text):
        ctk.CTkLabel(
            self.scroll, text=text,
            font=ctk.CTkFont(size=14, weight="bold"), text_color="#1b5e20",
        ).grid(row=row, column=0, padx=12, pady=(14, 2), sticky="w")
        return row + 1

    def _summary_card(self, r, s):
        r = self._hdr(r, "📈  Overall Summary")
        card = ctk.CTkFrame(self.scroll, fg_color="#e8f5e9", corner_radius=8)
        card.grid(row=r, column=0, sticky="ew", padx=12, pady=4); r += 1
        card.grid_columnconfigure((1, 3, 5, 7, 9), weight=1)

        fields = [
            ("Total Dockets",  str(s.get("total_dockets",0))),
            ("Total Articles", str(s.get("total_articles",0))),
            ("Total Postage",  f"₹{s.get('total_postage',0):,.2f}"),
            ("Total GST",      f"₹{s.get('total_gst',0):,.2f}"),
            ("Grand Total",    f"₹{s.get('grand_total',0):,.2f}"),
        ]
        for i, (lbl, val) in enumerate(fields):
            ctk.CTkLabel(card, text=lbl + ":",
                         font=ctk.CTkFont(weight="bold"), text_color="#1565c0"
                         ).grid(row=0, column=i*2, padx=(16,2), pady=12, sticky="w")
            ctk.CTkLabel(card, text=val,
                         font=ctk.CTkFont(size=13, weight="bold"), text_color="#1b5e20"
                         ).grid(row=0, column=i*2+1, padx=(2,16), pady=12, sticky="w")
        return r

    # ── Daily table ───────────────────────────────────────────────────────────
    def _daily_table(self, r, dockets, df, dt, mid, ds):
        r = self._hdr(r, "📅  Day-by-Day Summary")

        # Group by date
        by_date = {}
        for d in dockets:
            k = d.docket_date.isoformat()
            if k not in by_date:
                by_date[k] = {"dockets": 0, "articles": 0, "postage": 0.0, "gst": 0.0, "total": 0.0}
            by_date[k]["dockets"]  += 1
            by_date[k]["articles"] += d.total_articles
            by_date[k]["postage"]  += d.total_postage
            by_date[k]["gst"]      += d.total_gst
            by_date[k]["total"]    += d.grand_total

        if not by_date:
            ctk.CTkLabel(self.scroll, text="No data for this period.", text_color="gray"
                         ).grid(row=r, column=0, padx=20, pady=6, sticky="w"); return r+1

        t = ctk.CTkFrame(self.scroll)
        t.grid(row=r, column=0, sticky="ew", padx=12, pady=4); r += 1

        headers = ["Date", "Dockets", "Articles", "Postage (₹)", "GST (₹)", "Grand Total (₹)"]
        widths  = [120, 80, 80, 130, 110, 150]
        hdr = ctk.CTkFrame(t, fg_color="#1565c0", corner_radius=4)
        hdr.pack(fill="x", pady=1)
        for i, (h, w) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(hdr, text=h, width=w, font=ctk.CTkFont(weight="bold", size=11),
                         text_color="white", anchor="center"
                         ).grid(row=0, column=i, padx=3, pady=5)

        for idx, (d_str, v) in enumerate(sorted(by_date.items(), reverse=True)):
            bg = "#f0f4ff" if idx % 2 == 0 else "#ffffff"
            row_f = ctk.CTkFrame(t, fg_color=bg)
            row_f.pack(fill="x", pady=1)
            vals = [d_str, str(v["dockets"]), str(v["articles"]),
                    f"{v['postage']:,.2f}", f"{v['gst']:,.2f}", f"₹{v['total']:,.2f}"]
            for i, (val, w) in enumerate(zip(vals, widths)):
                ctk.CTkLabel(row_f, text=val, width=w, anchor="center",
                             font=ctk.CTkFont(size=11)
                             ).grid(row=0, column=i, padx=3, pady=3)
        return r

    # ── Machine breakdown ─────────────────────────────────────────────────────
    def _machine_table(self, r, rows):
        r = self._hdr(r, "🖨️  Machine-wise Breakdown")
        if not rows:
            ctk.CTkLabel(self.scroll, text="No machine data.", text_color="gray"
                         ).grid(row=r, column=0, padx=20, pady=6, sticky="w"); return r+1

        t = ctk.CTkFrame(self.scroll)
        t.grid(row=r, column=0, sticky="ew", padx=12, pady=4); r += 1

        headers = ["Machine Code", "Machine Name", "Dockets", "Articles",
                   "Postage (₹)", "GST (₹)", "Grand Total (₹)"]
        widths  = [120, 200, 80, 80, 130, 110, 150]
        hdr = ctk.CTkFrame(t, fg_color="#1b5e20", corner_radius=4)
        hdr.pack(fill="x", pady=1)
        for i, (h, w) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(hdr, text=h, width=w, font=ctk.CTkFont(weight="bold", size=11),
                         text_color="white", anchor="center"
                         ).grid(row=0, column=i, padx=3, pady=5)

        for idx, m in enumerate(rows):
            bg = "#e8f5e9" if idx % 2 == 0 else "#f1f8e9"
            row_f = ctk.CTkFrame(t, fg_color=bg)
            row_f.pack(fill="x", pady=1)
            vals = [m["machine_code"], m["machine_name"],
                    str(m["total_dockets"]), str(m["total_articles"]),
                    f"{m['total_postage']:,.2f}", f"{m['total_gst']:,.2f}",
                    f"₹{m['grand_total']:,.2f}"]
            for i, (v, w) in enumerate(zip(vals, widths)):
                ctk.CTkLabel(row_f, text=v, width=w, anchor="center",
                             font=ctk.CTkFont(size=11)
                             ).grid(row=0, column=i, padx=3, pady=3)
        return r

    # ── Customer breakdown ────────────────────────────────────────────────────
    def _customer_table(self, r, rows):
        r = self._hdr(r, "👥  Customer-wise Breakdown")
        if not rows:
            ctk.CTkLabel(self.scroll, text="No customer data.", text_color="gray"
                         ).grid(row=r, column=0, padx=20, pady=6, sticky="w"); return r+1

        t = ctk.CTkFrame(self.scroll)
        t.grid(row=r, column=0, sticky="ew", padx=12, pady=4); r += 1

        headers = ["Customer", "Dockets", "Articles",
                   "Postage (₹)", "GST (₹)", "Grand Total (₹)"]
        widths  = [240, 80, 80, 130, 110, 150]
        hdr = ctk.CTkFrame(t, fg_color="#4a148c", corner_radius=4)
        hdr.pack(fill="x", pady=1)
        for i, (h, w) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(hdr, text=h, width=w, font=ctk.CTkFont(weight="bold", size=11),
                         text_color="white", anchor="center"
                         ).grid(row=0, column=i, padx=3, pady=5)

        for idx, c in enumerate(rows):
            bg = "#f3e5f5" if idx % 2 == 0 else "#fce4ec"
            row_f = ctk.CTkFrame(t, fg_color=bg)
            row_f.pack(fill="x", pady=1)
            vals = [c["customer_name"], str(c["total_dockets"]), str(c["total_articles"]),
                    f"{c['total_postage']:,.2f}", f"{c['total_gst']:,.2f}",
                    f"₹{c['grand_total']:,.2f}"]
            for i, (v, w) in enumerate(zip(vals, widths)):
                ctk.CTkLabel(row_f, text=v, width=w, anchor="center",
                             font=ctk.CTkFont(size=11)
                             ).grid(row=0, column=i, padx=3, pady=3)
        return r

    # ── CSV Export ────────────────────────────────────────────────────────────
    def _export_csv(self):
        if not hasattr(self, "_last_export"):
            messagebox.showwarning("No Data", "Run a report first."); return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"report_{self._last_export['df']}_to_{self._last_export['dt']}.csv"
        )
        if not path: return

        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)

                # Summary
                w.writerow(["INDIA POST FRANKING SYSTEM — REPORT"])
                w.writerow([f"Period: {self._last_export['df']} to {self._last_export['dt']}"])
                w.writerow([])
                s = self._last_export["summary"]
                w.writerow(["OVERALL SUMMARY"])
                w.writerow(["Total Dockets", "Total Articles", "Total Postage",
                             "Total GST", "Grand Total"])
                w.writerow([s.get("total_dockets", 0), s.get("total_articles", 0),
                             f"{s.get('total_postage',0):.2f}",
                             f"{s.get('total_gst',0):.2f}",
                             f"{s.get('grand_total',0):.2f}"])
                w.writerow([])

                # All dockets
                w.writerow(["DOCKET REGISTER"])
                w.writerow(["Docket No", "Date", "Customer", "Machine",
                             "Articles", "Postage", "GST", "Grand Total",
                             "Credit Before", "Credit After"])
                for d in self._last_export["daily_dockets"]:
                    w.writerow([
                        d.docket_number,
                        d.docket_date.strftime('%d-%m-%Y'),
                        d.customer.customer_name if d.customer else "",
                        d.machine.machine_code   if d.machine  else "",
                        d.total_articles,
                        f"{d.total_postage:.2f}",
                        f"{d.total_gst:.2f}",
                        f"{d.grand_total:.2f}",
                        f"{d.credit_before:.2f}",
                        f"{d.credit_after:.2f}",
                    ])
                w.writerow([])

                # Machine breakdown
                w.writerow(["MACHINE-WISE BREAKDOWN"])
                w.writerow(["Machine Code", "Machine Name", "Dockets",
                             "Articles", "Postage", "GST", "Grand Total"])
                for m in self._last_export["machine_rows"]:
                    w.writerow([m["machine_code"], m["machine_name"],
                                 m["total_dockets"], m["total_articles"],
                                 f"{m['total_postage']:.2f}",
                                 f"{m['total_gst']:.2f}",
                                 f"{m['grand_total']:.2f}"])
                w.writerow([])

                # Customer breakdown
                w.writerow(["CUSTOMER-WISE BREAKDOWN"])
                w.writerow(["Customer", "Dockets", "Articles",
                             "Postage", "GST", "Grand Total"])
                for c in self._last_export["customer_rows"]:
                    w.writerow([c["customer_name"],
                                 c["total_dockets"], c["total_articles"],
                                 f"{c['total_postage']:.2f}",
                                 f"{c['total_gst']:.2f}",
                                 f"{c['grand_total']:.2f}"])

            messagebox.showinfo("Exported", f"Report saved to:\n{path}")
            if os.name == "nt": os.startfile(path)

        except Exception as ex:
            messagebox.showerror("Export Error", str(ex))

    # ── PDF Export ────────────────────────────────────────────────────────────
    def _export_pdf(self):
        if not hasattr(self, "_last_export"):
            messagebox.showwarning("No Data", "Run a report first."); return
        try:
            e = self._last_export
            path = self.main_window.pdf_generator.generate_summary_report(
                date_from=e["df"], date_to=e["dt"],
                summary=e["summary"],
                machine_rows=e["machine_rows"],
                customer_rows=e["customer_rows"],
                daily_dockets=e["daily_dockets"],
            )
            import platform, subprocess, os
            messagebox.showinfo("PDF Exported", f"Report saved to:\n{path}")
            if platform.system() == "Darwin":  subprocess.call(["open", path])
            elif platform.system() == "Windows": os.startfile(path)
            else:  subprocess.call(["xdg-open", path])
        except Exception as ex:
            messagebox.showerror("Export Error", str(ex))
