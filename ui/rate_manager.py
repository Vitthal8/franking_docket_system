"""
Rate Manager UI — Full CRUD for Postal Rates & Weights
Manage: Article Type, Rate (₹), Weight From (g), Weight To (g),
        GST Applicable, GST Included, Description
"""

import customtkinter as ctk
from tkinter import messagebox
from config.gst_rules import PostalRateRepository


class RateManager(ctk.CTkFrame):
    """Full CRUD screen for postal rates and weight slabs."""

    def __init__(self, parent, main_window):
        super().__init__(parent)
        self.main_window = main_window
        self.repo = PostalRateRepository(main_window.db)
        self.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        self._editing_id: int | None = None

        self._build_ui()
        self._load_list()

    # ── Build UI ──────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Title
        ctk.CTkLabel(
            self, text="⚖️  Postal Rate & Weight Management",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=(16, 6), sticky="w")

        ctk.CTkLabel(
            self,
            text="Add, edit or deactivate postal rates and their weight ranges. "
                 "Changes take effect immediately in New Docket.",
            font=ctk.CTkFont(size=11), text_color="gray",
        ).grid(row=1, column=0, padx=20, pady=(0, 8), sticky="w")

        # ── Form ──────────────────────────────────────────────────────────────
        form = ctk.CTkFrame(self)
        form.grid(row=2, column=0, sticky="ew", padx=20, pady=4)
        form.grid_columnconfigure((1, 3), weight=1)

        def lbl(text, r, c):
            ctk.CTkLabel(form, text=text, font=ctk.CTkFont(weight="bold"),
                         anchor="w").grid(row=r, column=c, padx=(10, 2),
                                          pady=6, sticky="w")
        def ent(r, c, w=220, placeholder=""):
            e = ctk.CTkEntry(form, width=w, placeholder_text=placeholder)
            e.grid(row=r, column=c, padx=(2, 10), pady=6, sticky="ew")
            return e

        # Row 0 — Article type | Rate
        lbl("Article Type *", 0, 0)
        self.e_type = ent(0, 1, placeholder="e.g. SPEED POST (2kg)")

        lbl("Rate (₹) *", 0, 2)
        self.e_rate = ent(0, 3, placeholder="e.g. 89.50")

        # Row 1 — Weight From | Weight To
        lbl("Weight From (g)", 1, 0)
        self.e_wt_from = ent(1, 1, placeholder="0")

        lbl("Weight To (g)", 1, 2)
        self.e_wt_to = ent(1, 3, placeholder="0 = unlimited")

        # Row 2 — GST Applicable | GST Included
        self.gst_applicable_var = ctk.BooleanVar(value=True)
        self.gst_included_var   = ctk.BooleanVar(value=True)

        gst_frame = ctk.CTkFrame(form, fg_color="transparent")
        gst_frame.grid(row=2, column=0, columnspan=2,
                       padx=10, pady=6, sticky="w")
        ctk.CTkCheckBox(
            gst_frame, text="GST Applicable (18%)",
            variable=self.gst_applicable_var,
            command=self._on_gst_applicable_toggle,
        ).grid(row=0, column=0, padx=(0, 20))

        self.gst_included_cb = ctk.CTkCheckBox(
            gst_frame, text="GST Included in Rate",
            variable=self.gst_included_var)
        self.gst_included_cb.grid(row=0, column=1)

        # Row 2 — Description
        lbl("Description", 2, 2)
        self.e_desc = ent(2, 3, placeholder="Optional notes")

        # ── Buttons ───────────────────────────────────────────────────────────
        btn_row = ctk.CTkFrame(self)
        btn_row.grid(row=3, column=0, sticky="w", padx=20, pady=8)

        self.btn_save = ctk.CTkButton(
            btn_row, text="💾  Add Rate", command=self._save,
            width=140, fg_color="#2e7d32", hover_color="#1b5e20")
        self.btn_save.grid(row=0, column=0, padx=6)

        ctk.CTkButton(
            btn_row, text="🔄  Clear", command=self._clear,
            width=110, fg_color="#607d8b", hover_color="#455a64"
        ).grid(row=0, column=1, padx=6)

        self.btn_deactivate = ctk.CTkButton(
            btn_row, text="🗑  Deactivate", command=self._deactivate,
            width=130, fg_color="#c62828", hover_color="#b71c1c",
            state="disabled")
        self.btn_deactivate.grid(row=0, column=2, padx=6)

        self.btn_restore = ctk.CTkButton(
            btn_row, text="♻  Restore", command=self._restore,
            width=110, fg_color="#1565c0", hover_color="#0d47a1",
            state="disabled")
        self.btn_restore.grid(row=0, column=3, padx=6)

        self.btn_delete = ctk.CTkButton(
            btn_row, text="🗑🗑 Delete", command=self._delete_permanent,
            width=110, fg_color="#4a148c", hover_color="#311b92",
            state="disabled")
        self.btn_delete.grid(row=0, column=4, padx=6)

        self.status_lbl = ctk.CTkLabel(
            btn_row, text="", font=ctk.CTkFont(size=11), text_color="gray")
        self.status_lbl.grid(row=0, column=5, padx=12)

        # ── Search + show-inactive ────────────────────────────────────────────
        sf = ctk.CTkFrame(self)
        sf.grid(row=4, column=0, sticky="ew", padx=20, pady=(6, 0))
        sf.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(sf, text="🔍  Search:",
                     font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=0, padx=(10, 4), pady=6)
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._load_list())
        ctk.CTkEntry(sf, textvariable=self.search_var, width=240
                     ).grid(row=0, column=1, padx=4, pady=6, sticky="ew")

        self.show_inactive_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(sf, text="Show Inactive",
                        variable=self.show_inactive_var,
                        command=self._load_list
                        ).grid(row=0, column=2, padx=10)

        # ── List ──────────────────────────────────────────────────────────────
        ctk.CTkLabel(
            self, text="Configured Rates",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=5, column=0, padx=20, pady=(6, 0), sticky="w")

        self.list_frame = ctk.CTkScrollableFrame(self, height=300)
        self.list_frame.grid(row=6, column=0, sticky="nsew", padx=20, pady=(0, 16))
        self.grid_rowconfigure(6, weight=1)

    # ── Toggle GST Included state ─────────────────────────────────────────────
    def _on_gst_applicable_toggle(self):
        if self.gst_applicable_var.get():
            self.gst_included_cb.configure(state="normal")
        else:
            self.gst_included_var.set(False)
            self.gst_included_cb.configure(state="disabled")

    # ── Load list ─────────────────────────────────────────────────────────────
    def _load_list(self, *_):
        for w in self.list_frame.winfo_children():
            w.destroy()

        active_only = not self.show_inactive_var.get()
        rates = self.repo.get_all(active_only=active_only)

        q = self.search_var.get().strip().lower()
        if q:
            rates = [r for r in rates
                     if q in r['article_type'].lower()
                     or q in str(r['rate'])
                     or q in (r.get('description') or '').lower()]

        if not rates:
            ctk.CTkLabel(self.list_frame, text="No rates configured.",
                         text_color="gray").pack(padx=12, pady=12)
            return

        # Header
        headers = ["ID", "Article Type", "Rate (₹)", "Wt From (g)",
                   "Wt To (g)", "GST?", "Incl?", "Description",
                   "Status", "", "", ""]
        widths  = [35, 180, 80, 90, 80, 50, 50, 160, 65, 65, 65, 65]

        hdr = ctk.CTkFrame(self.list_frame)
        hdr.pack(fill="x", padx=2, pady=(0, 2))
        for i, (h, w) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(hdr, text=h, font=ctk.CTkFont(weight="bold"),
                         width=w, anchor="w"
                         ).grid(row=0, column=i, padx=3, pady=4)

        for rate in rates:
            active = bool(rate['is_active'])
            bg     = "#f0f8e8" if active else "#ffe0e0"
            row    = ctk.CTkFrame(self.list_frame, fg_color=bg)
            row.pack(fill="x", padx=2, pady=1)

            wt_to   = rate['weight_to']
            wt_to_s = f"{wt_to:.0f}" if wt_to and wt_to > 0 else "∞"

            vals = [
                str(rate['rate_id']),
                rate['article_type'],
                f"₹ {rate['rate']:.2f}",
                f"{rate['weight_from']:.0f}",
                wt_to_s,
                "✓" if rate['gst_applicable'] else "✗",
                "✓" if rate['gst_included']   else "✗",
                (rate.get('description') or "")[:28],
                "Active" if active else "Inactive",
            ]
            for i, (v, w) in enumerate(zip(vals, widths[:-3])):
                ctk.CTkLabel(row, text=v, width=w, anchor="w"
                             ).grid(row=0, column=i, padx=3, pady=3)

            col = len(vals)
            ctk.CTkButton(
                row, text="✏ Edit", width=60,
                fg_color="#1565c0", hover_color="#0d47a1",
                command=lambda r=rate: self._load_edit(r)
            ).grid(row=0, column=col, padx=3, pady=3); col += 1

            if active:
                ctk.CTkButton(
                    row, text="🗑 Off", width=55,
                    fg_color="#c62828", hover_color="#b71c1c",
                    command=lambda rid=rate['rate_id']: self._quick_deactivate(rid)
                ).grid(row=0, column=col, padx=3, pady=3)
            else:
                ctk.CTkButton(
                    row, text="♻ On", width=55,
                    fg_color="#2e7d32", hover_color="#1b5e20",
                    command=lambda rid=rate['rate_id']: self._quick_restore(rid)
                ).grid(row=0, column=col, padx=3, pady=3)
            col += 1

            ctk.CTkButton(
                row, text="🗑🗑 Del", width=65,
                fg_color="#4a148c", hover_color="#311b92",
                command=lambda rid=rate['rate_id'],
                              atype=rate['article_type']: self._quick_delete(rid, atype)
            ).grid(row=0, column=col, padx=3, pady=3)

    # ── Form helpers ──────────────────────────────────────────────────────────
    def _get(self, e: ctk.CTkEntry) -> str:
        return e.get().strip()

    def _set(self, e: ctk.CTkEntry, v: str):
        e.delete(0, "end")
        e.insert(0, v)

    def _clear(self):
        self._editing_id = None
        self.btn_save.configure(text="💾  Add Rate")
        self.btn_deactivate.configure(state="disabled")
        self.btn_restore.configure(state="disabled")
        self.btn_delete.configure(state="disabled")
        self.status_lbl.configure(text="")
        for e, v in [(self.e_type, ""), (self.e_rate, ""),
                     (self.e_wt_from, ""), (self.e_wt_to, ""),
                     (self.e_desc, "")]:
            self._set(e, v)
        self.gst_applicable_var.set(True)
        self.gst_included_var.set(True)
        self.gst_included_cb.configure(state="normal")

    def _load_edit(self, r: dict):
        self._editing_id = r['rate_id']
        self.btn_save.configure(text="💾  Update Rate")
        self.status_lbl.configure(
            text=f"Editing: {r['article_type']} (ID {r['rate_id']})",
            text_color="#1565c0")
        active = bool(r['is_active'])
        self.btn_deactivate.configure(state="normal" if active else "disabled")
        self.btn_restore.configure(state="disabled" if active else "normal")
        self.btn_delete.configure(state="normal")

        self._set(self.e_type,    r['article_type'])
        self._set(self.e_rate,    f"{r['rate']:.2f}")
        self._set(self.e_wt_from, f"{r['weight_from']:.0f}")
        self._set(self.e_wt_to,   f"{r['weight_to']:.0f}")
        self._set(self.e_desc,    r.get('description') or "")
        self.gst_applicable_var.set(bool(r['gst_applicable']))
        self.gst_included_var.set(bool(r['gst_included']))
        self._on_gst_applicable_toggle()

    # ── CRUD actions ──────────────────────────────────────────────────────────
    def _collect_form(self):
        """Validate & return form values, or raise ValueError with message."""
        atype = self._get(self.e_type)
        rate_s = self._get(self.e_rate)
        if not atype:
            raise ValueError("Article Type is required.")
        if not rate_s:
            raise ValueError("Rate is required.")
        try:
            rate = float(rate_s)
            if rate <= 0:
                raise ValueError
        except ValueError:
            raise ValueError("Rate must be a positive number (e.g. 22.42).")

        wt_from = float(self._get(self.e_wt_from) or 0)
        wt_to   = float(self._get(self.e_wt_to)   or 0)
        if wt_from < 0 or wt_to < 0:
            raise ValueError("Weight values cannot be negative.")
        if wt_to > 0 and wt_to < wt_from:
            raise ValueError("Weight To must be ≥ Weight From (0 = unlimited).")

        return (atype, rate, wt_from, wt_to,
                self.gst_applicable_var.get(),
                self.gst_included_var.get(),
                self._get(self.e_desc))

    def _save(self):
        try:
            args = self._collect_form()
        except ValueError as ex:
            messagebox.showerror("Validation", str(ex)); return

        try:
            if self._editing_id is None:
                self.repo.create(*args)
                messagebox.showinfo("Saved", f"Rate '₹{args[1]:.2f} – {args[0]}' added.")
            else:
                self.repo.update(self._editing_id, *args)
                messagebox.showinfo("Saved", f"Rate '₹{args[1]:.2f} – {args[0]}' updated.")
            self._clear()
            self._load_list()
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _deactivate(self):
        if self._editing_id is None: return
        if not messagebox.askyesno("Confirm",
                                   "Deactivate this rate?\n"
                                   "It will no longer appear in New Docket."): return
        self.repo.deactivate(self._editing_id)
        messagebox.showinfo("Done", "Rate deactivated.")
        self._clear(); self._load_list()

    def _restore(self):
        if self._editing_id is None: return
        self.repo.restore(self._editing_id)
        messagebox.showinfo("Done", "Rate restored to active.")
        self._clear(); self._load_list()

    def _delete_permanent(self):
        if self._editing_id is None: return
        if not messagebox.askyesno("Confirm Permanent Delete",
                                   "⚠  PERMANENTLY delete this rate?\n"
                                   "This cannot be undone.\n\n"
                                   "Tip: Use Deactivate to hide it instead."): return
        self.repo.delete_permanent(self._editing_id)
        messagebox.showinfo("Deleted", "Rate permanently deleted.")
        self._clear(); self._load_list()

    def _quick_deactivate(self, rate_id: int):
        self.repo.deactivate(rate_id); self._load_list()

    def _quick_restore(self, rate_id: int):
        self.repo.restore(rate_id); self._load_list()

    def _quick_delete(self, rate_id: int, atype: str):
        if not messagebox.askyesno("Confirm",
                                   f"Permanently delete '{atype}'?"): return
        self.repo.delete_permanent(rate_id); self._load_list()
