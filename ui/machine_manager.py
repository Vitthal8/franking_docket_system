"""
Machine Manager UI — Full CRUD (Create / Read / Update / Delete)
All 10 machine fields, search, show-inactive toggle,
inline Edit / Deactivate / Restore buttons on every list row.
"""

import customtkinter as ctk
from tkinter import messagebox
from models.machine import FrankingMachine


class MachineManager(ctk.CTkFrame):
    """Full CRUD machine management screen."""

    def __init__(self, parent, main_window):
        super().__init__(parent)
        self.main_window = main_window
        self.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(5, weight=1)   # list row expands

        self._editing_id: int | None = None   # None = Add mode
        self._build_ui()
        self._load_list()

    # ── Build UI ──────────────────────────────────────────────────────────────
    def _build_ui(self):

        # ── Title ─────────────────────────────────────────────────────────────
        ctk.CTkLabel(
            self, text="🖨️  Franking Machine Management",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=(16, 4), sticky="w")

        # ── Scrollable form ───────────────────────────────────────────────────
        form = ctk.CTkScrollableFrame(self, height=310)
        form.grid(row=1, column=0, sticky="ew", padx=20, pady=4)
        form.grid_columnconfigure((1, 3), weight=1)

        def lbl(text, r, c):
            ctk.CTkLabel(form, text=text, font=ctk.CTkFont(weight="bold"),
                         anchor="w").grid(row=r, column=c,
                                          padx=(10, 2), pady=5, sticky="w")

        def ent(r, c, w=240, ph=""):
            e = ctk.CTkEntry(form, width=w, placeholder_text=ph)
            e.grid(row=r, column=c, padx=(2, 10), pady=5, sticky="ew")
            return e

        # Row 0 – Machine Code | Machine Name
        lbl("Machine Code *",  0, 0);  self.e_code = ent(0, 1)
        lbl("Machine Name *",  0, 2);  self.e_name = ent(0, 3)

        # Row 1 – Location | Name of Licensee
        lbl("Location",        1, 0);  self.e_loc    = ent(1, 1)
        lbl("Name of Licensee *", 1, 2); self.e_lic_nm = ent(1, 3)

        # Row 2 – Licence ID | No. of Window Tickets
        lbl("Licence ID *",           2, 0);  self.e_lic_id = ent(2, 1)
        lbl("No. of Window Tickets",  2, 2);  self.e_win    = ent(2, 3, ph="0")

        # Row 3 – GST No | Store Last Docket
        lbl("Licensee GST No",   3, 0);  self.e_gst  = ent(3, 1, ph="e.g. 27ACPFS8951D1ZL")
        lbl("Store Last Docket", 3, 2);  self.e_last = ent(3, 3)

        # ── Credit separator ──────────────────────────────────────────────────
        ctk.CTkLabel(
            form, text="━━━  Credit Meter & Franking Details  ━━━",
            font=ctk.CTkFont(size=11, weight="bold"), text_color="#1565c0",
        ).grid(row=4, column=0, columnspan=4, padx=10, pady=(10, 4), sticky="w")

        # Row 5 – Credit Meter Before | Credit Meter After
        lbl("Credit Meter Before Franking", 5, 0);  self.e_cm_b = ent(5, 1, ph="0.00")
        lbl("Credit Meter After Franking",  5, 2);  self.e_cm_a = ent(5, 3, ph="0.00")

        # Row 6 – Credit Before (₹) | Credit After (₹)
        lbl("Credit Before Franking (₹)",  6, 0);  self.e_cr_b = ent(6, 1, ph="0.00")
        lbl("Credit After Franking (₹)",   6, 2);  self.e_cr_a = ent(6, 3, ph="0.00")

        # Row 7 – Ascending Meter | Total Dispatches
        lbl("Ascending Meter",   7, 0);  self.e_asc = ent(7, 1, ph="0.00")
        lbl("Total Dispatches",  7, 2);  self.e_disp = ent(7, 3, ph="0")

        # Default zeros
        for e, v in [(self.e_win, "0"),
                     (self.e_cm_b, "0.00"), (self.e_cm_a, "0.00"),
                     (self.e_cr_b, "0.00"), (self.e_cr_a, "0.00"),
                     (self.e_asc, "0.00"),  (self.e_disp, "0")]:
            e.insert(0, v)

        # ── Action buttons ────────────────────────────────────────────────────
        btn_row = ctk.CTkFrame(self)
        btn_row.grid(row=2, column=0, sticky="w", padx=20, pady=8)

        self.btn_save = ctk.CTkButton(
            btn_row, text="💾  Add Machine", command=self._save,
            width=150, fg_color="#2e7d32", hover_color="#1b5e20")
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

        self.status_lbl = ctk.CTkLabel(
            btn_row, text="", font=ctk.CTkFont(size=11), text_color="gray")
        self.status_lbl.grid(row=0, column=4, padx=12)

        # ── Search bar ────────────────────────────────────────────────────────
        sf = ctk.CTkFrame(self)
        sf.grid(row=3, column=0, sticky="ew", padx=20, pady=(6, 0))
        sf.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(sf, text="🔍  Search:",
                     font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=0, padx=(10, 4), pady=6)
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._load_list())
        ctk.CTkEntry(sf, textvariable=self.search_var, width=280
                     ).grid(row=0, column=1, padx=4, pady=6, sticky="ew")

        self.show_inactive_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(sf, text="Show Inactive",
                        variable=self.show_inactive_var,
                        command=self._load_list
                        ).grid(row=0, column=2, padx=10)

        # ── List ──────────────────────────────────────────────────────────────
        ctk.CTkLabel(
            self, text="Registered Machines",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=4, column=0, padx=20, pady=(6, 0), sticky="w")

        self.list_frame = ctk.CTkScrollableFrame(self, height=260)
        self.list_frame.grid(row=5, column=0, sticky="nsew", padx=20, pady=(0, 16))

    # ── Load list ─────────────────────────────────────────────────────────────
    def _load_list(self, *_):
        for w in self.list_frame.winfo_children():
            w.destroy()

        active_only = not self.show_inactive_var.get()
        machines    = self.main_window.machine_repo.get_all(active_only=active_only)

        # Filter by search
        q = self.search_var.get().strip().lower()
        if q:
            machines = [m for m in machines
                        if q in m.machine_code.lower()
                        or q in m.machine_name.lower()
                        or q in (m.location or "").lower()
                        or q in m.licensee_name.lower()
                        or q in m.license_id.lower()]

        if not machines:
            ctk.CTkLabel(self.list_frame, text="No machines found.",
                         text_color="gray").pack(padx=12, pady=12)
            return

        # Header
        headers = ["Code", "Machine Name", "Location", "Licensee",
                   "Lic. ID", "Tickets", "Last Docket",
                   "CM Before", "CM After", "Cr Before (₹)", "Cr After (₹)",
                   "Asc. Meter", "Dispatches",
                   "Status", "", "", ""]
        widths  = [70, 130, 100, 120, 90, 50, 90, 85, 85, 90, 90, 90, 80, 60, 65, 70, 65]

        hdr = ctk.CTkFrame(self.list_frame)
        hdr.pack(fill="x", padx=2, pady=(0, 2))
        for i, (h, w) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(hdr, text=h, font=ctk.CTkFont(weight="bold"),
                         width=w, anchor="w"
                         ).grid(row=0, column=i, padx=3, pady=4)

        for m in machines:
            bg  = "#f0f4ff" if m.is_active else "#ffe0e0"
            row = ctk.CTkFrame(self.list_frame, fg_color=bg)
            row.pack(fill="x", padx=2, pady=1)

            vals = [
                m.machine_code,
                m.machine_name,
                m.location              or "—",
                m.licensee_name,
                m.license_id,
                str(m.window_ticket_count),
                m.last_docket_store     or "—",
                f"{m.credit_meter_before:,.2f}",
                f"{m.credit_meter_after:,.2f}",
                f"₹{m.credit_before_franking:,.2f}",
                f"₹{m.credit_after_franking:,.2f}",
                f"{m.ascending_meter:,.2f}",
                str(m.dispatch_count),
                "Active" if m.is_active else "Inactive",
            ]
            for i, (v, w) in enumerate(zip(vals, widths[:-3])):
                ctk.CTkLabel(row, text=v, width=w, anchor="w"
                             ).grid(row=0, column=i, padx=3, pady=3)

            col = len(vals)

            # ✏ Edit
            ctk.CTkButton(
                row, text="✏ Edit", width=62,
                fg_color="#1565c0", hover_color="#0d47a1",
                command=lambda machine=m: self._load_edit(machine)
            ).grid(row=0, column=col, padx=3, pady=3); col += 1

            # 🗑 Deactivate  OR  ♻ Restore
            if m.is_active:
                ctk.CTkButton(
                    row, text="🗑 Deact", width=68,
                    fg_color="#c62828", hover_color="#b71c1c",
                    command=lambda mid=m.machine_id: self._quick_deactivate(mid)
                ).grid(row=0, column=col, padx=3, pady=3)
            else:
                ctk.CTkButton(
                    row, text="♻ Restore", width=78,
                    fg_color="#2e7d32", hover_color="#1b5e20",
                    command=lambda mid=m.machine_id: self._quick_restore(mid)
                ).grid(row=0, column=col, padx=3, pady=3)
            col += 1

            # 🗑🗑 Hard Delete
            ctk.CTkButton(
                row, text="🗑🗑 Del", width=62,
                fg_color="#4a148c", hover_color="#311b92",
                command=lambda mid=m.machine_id,
                              mc=m.machine_code: self._quick_hard_delete(mid, mc)
            ).grid(row=0, column=col, padx=3, pady=3)

    # ── Form helpers ──────────────────────────────────────────────────────────
    def _get(self, e: ctk.CTkEntry) -> str:
        return e.get().strip()

    def _set(self, e: ctk.CTkEntry, v: str):
        e.delete(0, "end")
        e.insert(0, v)

    def _clear(self):
        self._editing_id = None
        self.btn_save.configure(text="💾  Add Machine")
        self.btn_deactivate.configure(state="disabled")
        self.btn_restore.configure(state="disabled")
        self.status_lbl.configure(text="")
        for e, v in [
            (self.e_code, ""), (self.e_name, ""),
            (self.e_loc, ""),  (self.e_lic_nm, ""),
            (self.e_lic_id,""), (self.e_win, "0"),
            (self.e_gst, ""), (self.e_last, ""),
            (self.e_cm_b, "0.00"), (self.e_cm_a, "0.00"),
            (self.e_cr_b, "0.00"), (self.e_cr_a, "0.00"),
            (self.e_asc,  "0.00"), (self.e_disp, "0"),
        ]:
            self._set(e, v)

    def _load_edit(self, m: FrankingMachine):
        self._editing_id = m.machine_id
        self.btn_save.configure(text="💾  Update Machine")
        self.status_lbl.configure(
            text=f"Editing: {m.machine_code} – {m.machine_name} (ID {m.machine_id})",
            text_color="#1565c0")

        if m.is_active:
            self.btn_deactivate.configure(state="normal")
            self.btn_restore.configure(state="disabled")
        else:
            self.btn_deactivate.configure(state="disabled")
            self.btn_restore.configure(state="normal")

        data = [
            (self.e_code,   m.machine_code),
            (self.e_name,   m.machine_name),
            (self.e_loc,    m.location or ""),
            (self.e_lic_nm, m.licensee_name),
            (self.e_lic_id, m.license_id),
            (self.e_gst, getattr(m, 'gst_number', '') or ''),
            (self.e_win,    str(m.window_ticket_count)),
            (self.e_last,   m.last_docket_store or ""),
            (self.e_cm_b,   f"{m.credit_meter_before:.2f}"),
            (self.e_cm_a,   f"{m.credit_meter_after:.2f}"),
            (self.e_cr_b,   f"{m.credit_before_franking:.2f}"),
            (self.e_cr_a,   f"{m.credit_after_franking:.2f}"),
            (self.e_asc,    f"{m.ascending_meter:.2f}"),
            (self.e_disp,   str(m.dispatch_count)),
        ]
        for e, v in data:
            self._set(e, v)

        try:
            self.e_code.focus_set()
        except Exception:
            pass

    # ── CRUD actions ──────────────────────────────────────────────────────────
    def _save(self):
        code   = self._get(self.e_code)
        name   = self._get(self.e_name)
        lic_nm = self._get(self.e_lic_nm)
        lic_id = self._get(self.e_lic_id)

        if not all([code, name, lic_nm, lic_id]):
            messagebox.showerror("Validation", "Fields marked * are required."); return

        try:
            tickets = int(self._get(self.e_win) or 0)
            cm_b    = float(self._get(self.e_cm_b) or 0)
            cm_a    = float(self._get(self.e_cm_a) or 0)
            cr_b    = float(self._get(self.e_cr_b) or 0)
            cr_a    = float(self._get(self.e_cr_a) or 0)
            asc     = float(self._get(self.e_asc)  or 0)
            disp    = int(self._get(self.e_disp)   or 0)
        except ValueError:
            messagebox.showerror("Validation",
                                 "Numeric fields must contain valid numbers."); return

        m = FrankingMachine(
            machine_id=self._editing_id,
            machine_code=code,
            machine_name=name,
            location=self._get(self.e_loc),
            licensee_name=lic_nm,
            license_id=lic_id,
            gst_number=self._get(self.e_gst),
            window_ticket_count=tickets,
            last_docket_store=self._get(self.e_last),
            credit_meter_before=cm_b,
            credit_meter_after=cm_a,
            credit_before_franking=cr_b,
            credit_after_franking=cr_a,
            ascending_meter=asc,
            dispatch_count=disp,
        )

        try:
            if self._editing_id is None:
                self.main_window.machine_repo.create(m)
                messagebox.showinfo("Saved", f"Machine '{code}' added successfully.")
            else:
                self.main_window.machine_repo.update(m)
                messagebox.showinfo("Updated", f"Machine '{code}' updated successfully.")
            self._clear()
            self._load_list()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _deactivate(self):
        if self._editing_id is None: return
        if not messagebox.askyesno("Confirm Deactivate",
                                   "Deactivate this machine?\n"
                                   "It will no longer appear in New Docket dropdowns."
                                   ): return
        self.main_window.machine_repo.delete(self._editing_id, soft=True)
        messagebox.showinfo("Done", "Machine deactivated.")
        self._clear()
        self._load_list()

    def _restore(self):
        if self._editing_id is None: return
        self.main_window.machine_repo.db.execute_update(
            "UPDATE franking_machines SET is_active=1, "
            "updated_at=CURRENT_TIMESTAMP WHERE machine_id=?",
            (self._editing_id,))
        messagebox.showinfo("Done", "Machine restored to active.")
        self._clear()
        self._load_list()

    # ── Quick inline buttons ──────────────────────────────────────────────────
    def _quick_deactivate(self, machine_id: int):
        if not messagebox.askyesno("Confirm",
                                   "Deactivate this machine?"): return
        self.main_window.machine_repo.delete(machine_id, soft=True)
        self._load_list()

    def _quick_restore(self, machine_id: int):
        self.main_window.machine_repo.db.execute_update(
            "UPDATE franking_machines SET is_active=1, "
            "updated_at=CURRENT_TIMESTAMP WHERE machine_id=?",
            (machine_id,))
        self._load_list()

    def _quick_hard_delete(self, machine_id: int, machine_code: str):
        # Block if dockets exist for this machine
        rows = self.main_window.db.execute_query(
            "SELECT COUNT(*) cnt FROM dockets WHERE machine_id=?", (machine_id,))
        count = rows[0]['cnt'] if rows else 0
        if count > 0:
            messagebox.showerror(
                "Cannot Delete",
                f"Machine '{machine_code}' has {count} docket(s) on record.\n\n"
                "You cannot permanently delete a machine that has dockets.\n"
                "Use Deactivate to hide it from new docket dropdowns instead."
            )
            return
        if not messagebox.askyesno(
            "Confirm Permanent Delete",
            f"⚠  PERMANENTLY delete machine '{machine_code}'?\n"
            "This action cannot be undone.\n\n"
            "Tip: Use Deactivate to safely hide it instead."
        ): return
        self.main_window.machine_repo.delete(machine_id, soft=False)
        messagebox.showinfo("Deleted", f"Machine '{machine_code}' permanently deleted.")
        if self._editing_id == machine_id:
            self._clear()
        self._load_list()
