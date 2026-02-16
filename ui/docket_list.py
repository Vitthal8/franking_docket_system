"""
Docket List — View / Search / Filter / Delete dockets
Search: docket number, customer name
Filter: date range, machine, customer
Actions: View PDF, Delete
"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import date, timedelta


class DocketList(ctk.CTkFrame):

    def __init__(self, parent, main_window):
        super().__init__(parent)
        self.main_window = main_window
        self.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        self._build_ui()
        self._load()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Title
        ctk.CTkLabel(
            self, text="📋  Docket Register",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=(14, 6), sticky="w")

        # ── Filter bar ───────────────────────────────────────────────────────
        fb = ctk.CTkFrame(self)
        fb.grid(row=1, column=0, sticky="ew", padx=20, pady=4)

        # Search
        ctk.CTkLabel(fb, text="🔍", font=ctk.CTkFont(size=14)
                     ).grid(row=0, column=0, padx=(10, 2))
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._load())
        ctk.CTkEntry(fb, textvariable=self.search_var, width=200,
                     placeholder_text="Docket # or customer…"
                     ).grid(row=0, column=1, padx=4, pady=8)

        # Date From
        ctk.CTkLabel(fb, text="From:", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=2, padx=(14, 2))
        self.date_from = ctk.CTkEntry(fb, width=110, placeholder_text="YYYY-MM-DD")
        self.date_from.insert(0, date.today().replace(day=1).isoformat())
        self.date_from.grid(row=0, column=3, padx=4)

        # Date To
        ctk.CTkLabel(fb, text="To:", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=4, padx=(10, 2))
        self.date_to = ctk.CTkEntry(fb, width=110, placeholder_text="YYYY-MM-DD")
        self.date_to.insert(0, date.today().isoformat())
        self.date_to.grid(row=0, column=5, padx=4)

        # Machine filter
        ctk.CTkLabel(fb, text="Machine:", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=6, padx=(14, 2))
        machines = self.main_window.machine_repo.get_all(active_only=False)
        self._machine_map = {f"{m.machine_code}": m.machine_id for m in machines}
        m_opts = ["All Machines"] + list(self._machine_map.keys())
        self.machine_var = ctk.StringVar(value="All Machines")
        ctk.CTkOptionMenu(fb, variable=self.machine_var, values=m_opts, width=160
                          ).grid(row=0, column=7, padx=4)

        # Buttons
        ctk.CTkButton(fb, text="🔎 Search", command=self._load, width=90,
                      fg_color="#1565c0", hover_color="#0d47a1"
                      ).grid(row=0, column=8, padx=6)

        ctk.CTkButton(fb, text="📅 Today", command=self._filter_today, width=80,
                      fg_color="#607d8b", hover_color="#455a64"
                      ).grid(row=0, column=9, padx=2)

        ctk.CTkButton(fb, text="📅 This Month", command=self._filter_month, width=100,
                      fg_color="#607d8b", hover_color="#455a64"
                      ).grid(row=0, column=10, padx=2)

        ctk.CTkButton(fb, text="🗂 All Time", command=self._filter_all, width=90,
                      fg_color="#607d8b", hover_color="#455a64"
                      ).grid(row=0, column=11, padx=6)

        # ── Summary row ──────────────────────────────────────────────────────
        sf = ctk.CTkFrame(self, fg_color="#e3f2fd", corner_radius=6)
        sf.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 4))

        self.lbl_count   = ctk.CTkLabel(sf, text="Dockets: 0",
                                         font=ctk.CTkFont(size=12, weight="bold"),
                                         text_color="#1565c0")
        self.lbl_count.grid(row=0, column=0, padx=20, pady=6)

        self.lbl_articles = ctk.CTkLabel(sf, text="Articles: 0",
                                          font=ctk.CTkFont(size=12, weight="bold"),
                                          text_color="#1565c0")
        self.lbl_articles.grid(row=0, column=1, padx=20, pady=6)

        self.lbl_postage  = ctk.CTkLabel(sf, text="Postage: ₹0.00",
                                          font=ctk.CTkFont(size=12, weight="bold"),
                                          text_color="#2e7d32")
        self.lbl_postage.grid(row=0, column=2, padx=20, pady=6)

        self.lbl_gst      = ctk.CTkLabel(sf, text="GST: ₹0.00",
                                          font=ctk.CTkFont(size=12, weight="bold"),
                                          text_color="#2e7d32")
        self.lbl_gst.grid(row=0, column=3, padx=20, pady=6)

        self.lbl_total    = ctk.CTkLabel(sf, text="Grand Total: ₹0.00",
                                          font=ctk.CTkFont(size=14, weight="bold"),
                                          text_color="#1b5e20")
        self.lbl_total.grid(row=0, column=4, padx=20, pady=6)

        # ── List ─────────────────────────────────────────────────────────────
        self.list_frame = ctk.CTkScrollableFrame(self, height=500)
        self.list_frame.grid(row=3, column=0, sticky="nsew", padx=20, pady=(0, 14))

    # ── Quick filter helpers ──────────────────────────────────────────────────
    def _set_dates(self, from_d, to_d):
        self.date_from.delete(0, "end"); self.date_from.insert(0, from_d)
        self.date_to.delete(0, "end");   self.date_to.insert(0, to_d)
        self._load()

    def _filter_today(self):
        t = date.today().isoformat()
        self._set_dates(t, t)

    def _filter_month(self):
        today = date.today()
        self._set_dates(today.replace(day=1).isoformat(), today.isoformat())

    def _filter_all(self):
        self._set_dates("2000-01-01", "2099-12-31")

    # ── Load / refresh ────────────────────────────────────────────────────────
    def _load(self, *_):
        for w in self.list_frame.winfo_children():
            w.destroy()

        search   = self.search_var.get().strip()
        df       = self.date_from.get().strip() or "2000-01-01"
        dt       = self.date_to.get().strip()   or "2099-12-31"
        sel_mach = self.machine_var.get()
        mid      = self._machine_map.get(sel_mach) if sel_mach != "All Machines" else None

        dockets = self.main_window.docket_service.search_dockets(
            search=search, date_from=df, date_to=dt, machine_id=mid)

        # Update summary
        tot_a = sum(d.total_articles for d in dockets)
        tot_p = sum(d.total_postage  for d in dockets)
        tot_g = sum(d.total_gst      for d in dockets)
        tot_t = sum(d.grand_total    for d in dockets)
        self.lbl_count.configure(text=f"Dockets: {len(dockets)}")
        self.lbl_articles.configure(text=f"Articles: {tot_a}")
        self.lbl_postage.configure(text=f"Postage: ₹{tot_p:,.2f}")
        self.lbl_gst.configure(text=f"GST: ₹{tot_g:,.2f}")
        self.lbl_total.configure(text=f"Grand Total: ₹{tot_t:,.2f}")

        if not dockets:
            ctk.CTkLabel(self.list_frame, text="No dockets found for the selected filters.",
                         text_color="gray", font=ctk.CTkFont(size=13)
                         ).pack(padx=20, pady=30)
            return

        # Header
        headers = ["Docket No", "Date", "Customer", "Machine",
                   "Articles", "Postage (₹)", "GST (₹)", "Grand Total (₹)",
                   "CM Before", "CM After", "", "", ""]
        widths  = [160, 90, 170, 100, 65, 100, 80, 120, 100, 100, 75, 90, 75]

        hdr = ctk.CTkFrame(self.list_frame)
        hdr.pack(fill="x", padx=2, pady=(0, 2))
        for i, (h, w) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(hdr, text=h, font=ctk.CTkFont(weight="bold"),
                         width=w, anchor="w"
                         ).grid(row=0, column=i, padx=3, pady=5)

        # Rows
        for docket in dockets:
            cust_name = docket.customer.customer_name[:22] if docket.customer else "—"
            mach_code = docket.machine.machine_code        if docket.machine  else "—"

            bg = "#f9f9f9" if dockets.index(docket) % 2 == 0 else "#ffffff"
            row = ctk.CTkFrame(self.list_frame, fg_color=bg)
            row.pack(fill="x", padx=2, pady=1)

            vals = [
                docket.docket_number,
                docket.docket_date.strftime('%d-%m-%Y'),
                cust_name,
                mach_code,
                str(docket.total_articles),
                f"{docket.total_postage:,.2f}",
                f"{docket.total_gst:,.2f}",
                f"₹{docket.grand_total:,.2f}",
                f"{docket.credit_before:,.2f}",
                f"{docket.credit_after:,.2f}",
            ]
            for i, (v, w) in enumerate(zip(vals, widths[:-2])):
                ctk.CTkLabel(row, text=v, width=w, anchor="w"
                             ).grid(row=0, column=i, padx=3, pady=4)

            col = len(vals)

            ctk.CTkButton(
                row, text="✏ Edit", width=70,
                fg_color="#e65100", hover_color="#bf360c",
                command=lambda d=docket: self._edit(d)
            ).grid(row=0, column=col, padx=3, pady=4); col += 1

            ctk.CTkButton(
                row, text="🖨 PDF", width=80,
                fg_color="#1565c0", hover_color="#0d47a1",
                command=lambda did=docket.docket_id: self.main_window.view_docket(did)
            ).grid(row=0, column=col, padx=3, pady=4); col += 1

            ctk.CTkButton(
                row, text="🗑 Delete", width=72,
                fg_color="#c62828", hover_color="#b71c1c",
                command=lambda did=docket.docket_id,
                              dn=docket.docket_number: self._delete(did, dn)
            ).grid(row=0, column=col, padx=3, pady=4)

    # ── Edit ─────────────────────────────────────────────────────────────────
    def _edit(self, docket):
        """Open edit window for a docket."""
        full = self.main_window.docket_service.get_docket_with_details(docket.docket_id)
        if not full:
            messagebox.showerror("Error", "Could not load docket details."); return
        from ui.edit_docket import EditDocketWindow
        win = EditDocketWindow(self, self.main_window, full)
        self.wait_window(win)
        self._load()   # refresh list after edit closes

    # ── Delete ────────────────────────────────────────────────────────────────
    def _delete(self, docket_id: int, docket_number: str):
        if not messagebox.askyesno(
            "Confirm Delete",
            f"Permanently delete docket '{docket_number}'?\n"
            "This will also delete all its article records."
        ):
            return
        ok, msg = self.main_window.docket_service.delete_docket(docket_id)
        if ok:
            messagebox.showinfo("Deleted", msg)
            self.main_window.refresh_daily_count()
            self._load()
        else:
            messagebox.showerror("Error", msg)
