"""
Customer Manager UI — Full CRUD
Create / Read / Update / Delete (soft) with search
"""

import customtkinter as ctk
from tkinter import messagebox
from models.customer import Customer


class CustomerManager(ctk.CTkFrame):
    """Full CRUD customer management screen."""

    def __init__(self, parent, main_window):
        super().__init__(parent)
        self.main_window = main_window
        self.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        self._editing_id: int | None = None   # None = Add mode

        self._build_ui()
        self._load_list()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Title
        ctk.CTkLabel(
            self, text="👥  Customer Management",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=(16, 6), sticky="w")

        # ── Form ──────────────────────────────────────────────────────────────
        form = ctk.CTkFrame(self)
        form.grid(row=1, column=0, sticky="ew", padx=20, pady=4)
        form.grid_columnconfigure((1, 3), weight=1)

        def lbl(text, row, col):
            ctk.CTkLabel(form, text=text, font=ctk.CTkFont(weight="bold"),
                         anchor="w").grid(row=row, column=col, padx=(10,2),
                                          pady=6, sticky="w")
        def ent(row, col, w=260):
            e = ctk.CTkEntry(form, width=w)
            e.grid(row=row, column=col, padx=(2,10), pady=6, sticky="ew")
            return e

        # Row 0
        lbl("Customer Name *", 0, 0);  self.e_name    = ent(0, 1)
        lbl("Contact Person",  0, 2);  self.e_contact = ent(0, 3)

        # Row 1
        lbl("Phone",     1, 0);  self.e_phone = ent(1, 1)
        lbl("Email",     1, 2);  self.e_email = ent(1, 3)

        # Row 2
        lbl("GST Number", 2, 0); self.e_gst = ent(2, 1)

        # Row 3 – address (full width textbox)
        lbl("Address *", 3, 0)
        self.e_addr = ctk.CTkTextbox(form, width=260, height=55)
        self.e_addr.grid(row=3, column=1, columnspan=3, padx=(2,10),
                         pady=6, sticky="ew")

        # ── Buttons ───────────────────────────────────────────────────────────
        btn_row = ctk.CTkFrame(self)
        btn_row.grid(row=2, column=0, sticky="w", padx=20, pady=8)

        self.btn_save = ctk.CTkButton(
            btn_row, text="💾  Add Customer", command=self._save,
            width=150, fg_color="#2e7d32", hover_color="#1b5e20")
        self.btn_save.grid(row=0, column=0, padx=6)

        ctk.CTkButton(
            btn_row, text="🔄  Clear", command=self._clear,
            width=110, fg_color="#607d8b", hover_color="#455a64"
        ).grid(row=0, column=1, padx=6)

        self.btn_delete = ctk.CTkButton(
            btn_row, text="🗑  Deactivate", command=self._delete,
            width=130, fg_color="#c62828", hover_color="#b71c1c",
            state="disabled")
        self.btn_delete.grid(row=0, column=2, padx=6)

        self.btn_restore = ctk.CTkButton(
            btn_row, text="♻  Restore", command=self._restore,
            width=110, fg_color="#1565c0", hover_color="#0d47a1",
            state="disabled")
        self.btn_restore.grid(row=0, column=3, padx=6)

        # Status label
        self.status_lbl = ctk.CTkLabel(
            btn_row, text="", font=ctk.CTkFont(size=11), text_color="gray")
        self.status_lbl.grid(row=0, column=4, padx=12)

        # ── Search + list ─────────────────────────────────────────────────────
        search_row = ctk.CTkFrame(self)
        search_row.grid(row=3, column=0, sticky="ew", padx=20, pady=(8,2))
        search_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(search_row, text="🔍  Search:",
                     font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=0, padx=(10,4), pady=6)
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._load_list())
        ctk.CTkEntry(search_row, textvariable=self.search_var, width=280
                     ).grid(row=0, column=1, padx=4, pady=6, sticky="ew")

        self.show_inactive_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            search_row, text="Show Inactive",
            variable=self.show_inactive_var,
            command=self._load_list,
        ).grid(row=0, column=2, padx=10)

        ctk.CTkLabel(
            self, text="Customer List",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=4, column=0, padx=20, pady=(4,0), sticky="w")

        self.list_frame = ctk.CTkScrollableFrame(self, height=260)
        self.list_frame.grid(row=5, column=0, sticky="nsew", padx=20, pady=(0,16))

    # ── List ──────────────────────────────────────────────────────────────────
    def _load_list(self, *_):
        for w in self.list_frame.winfo_children():
            w.destroy()

        active_only = not self.show_inactive_var.get()
        customers   = self.main_window.customer_repo.get_all(active_only=active_only)

        # Filter by search
        q = self.search_var.get().strip().lower()
        if q:
            customers = [c for c in customers
                         if q in c.customer_name.lower()
                         or q in (c.phone_number or "").lower()
                         or q in (c.contact_person or "").lower()]

        if not customers:
            ctk.CTkLabel(self.list_frame, text="No customers found.",
                         text_color="gray").pack(padx=12, pady=12)
            return

        # Header
        hdr = ctk.CTkFrame(self.list_frame)
        hdr.pack(fill="x", padx=2, pady=(0,2))
        for i, (h, w) in enumerate(zip(
            ["ID", "Name", "Contact", "Phone", "Email", "GST No", "Status", "Edit", "Del/Restore", "☠ Perm Del"],
            [40, 200, 140, 110, 180, 130, 70, 65, 80, 80]
        )):
            ctk.CTkLabel(hdr, text=h, font=ctk.CTkFont(weight="bold"),
                         width=w, anchor="w"
                         ).grid(row=0, column=i, padx=3, pady=4)

        for c in customers:
            bg = "#f0f4ff" if c.is_active else "#ffe0e0"
            row = ctk.CTkFrame(self.list_frame, fg_color=bg)
            row.pack(fill="x", padx=2, pady=1)

            vals = [
                str(c.customer_id),
                c.customer_name,
                c.contact_person or "—",
                c.phone_number   or "—",
                c.email          or "—",
                c.gst_number     or "—",
                "Active" if c.is_active else "Inactive",
            ]
            widths = [40, 200, 140, 110, 180, 130, 70]  # data cols
            for i, (v, w) in enumerate(zip(vals, widths)):
                ctk.CTkLabel(row, text=v, width=w, anchor="w"
                             ).grid(row=0, column=i, padx=3, pady=3)

            ctk.CTkButton(
                row, text="✏ Edit", width=65,
                fg_color="#1565c0", hover_color="#0d47a1",
                command=lambda cust=c: self._load_edit(cust)
            ).grid(row=0, column=7, padx=3, pady=3)

            if c.is_active:
                ctk.CTkButton(
                    row, text="🗑 Deact", width=75,
                    fg_color="#e65100", hover_color="#bf360c",
                    command=lambda cid=c.customer_id: self._quick_delete(cid)
                ).grid(row=0, column=8, padx=3, pady=3)
            else:
                ctk.CTkButton(
                    row, text="♻ Restore", width=80,
                    fg_color="#2e7d32", hover_color="#1b5e20",
                    command=lambda cid=c.customer_id: self._quick_restore(cid)
                ).grid(row=0, column=8, padx=3, pady=3)

            ctk.CTkButton(
                row, text="☠ Delete", width=78,
                fg_color="#4a000a", hover_color="#7f0000",
                command=lambda cid=c.customer_id, cn=c.customer_name: self._quick_hard_delete(cid, cn)
            ).grid(row=0, column=9, padx=3, pady=3)

    # ── Form helpers ──────────────────────────────────────────────────────────
    def _set(self, entry, value: str):
        if isinstance(entry, ctk.CTkTextbox):
            entry.delete("1.0", "end")
            entry.insert("1.0", value)
        else:
            entry.delete(0, "end")
            entry.insert(0, value)

    def _get(self, entry) -> str:
        if isinstance(entry, ctk.CTkTextbox):
            return entry.get("1.0", "end").strip()
        return entry.get().strip()

    def _clear(self):
        self._editing_id = None
        self.btn_save.configure(text="💾  Add Customer")
        self.btn_delete.configure(state="disabled")
        self.btn_restore.configure(state="disabled")
        self.status_lbl.configure(text="")
        for e in (self.e_name, self.e_contact, self.e_phone,
                  self.e_email, self.e_gst, self.e_addr):
            self._set(e, "")

    def _load_edit(self, c: Customer):
        self._editing_id = c.customer_id
        self.btn_save.configure(text="💾  Update Customer")
        self.status_lbl.configure(
            text=f"Editing: {c.customer_name} (ID {c.customer_id})",
            text_color="#1565c0")
        # Toggle delete/restore based on status
        if c.is_active:
            self.btn_delete.configure(state="normal")
            self.btn_restore.configure(state="disabled")
        else:
            self.btn_delete.configure(state="disabled")
            self.btn_restore.configure(state="normal")

        self._set(self.e_name,    c.customer_name)
        self._set(self.e_contact, c.contact_person or "")
        self._set(self.e_phone,   c.phone_number   or "")
        self._set(self.e_email,   c.email          or "")
        self._set(self.e_gst,     c.gst_number     or "")
        self._set(self.e_addr,    c.customer_address)

        # Scroll form into view
        try:
            self.e_name.focus_set()
        except Exception:
            pass

    # ── CRUD actions ──────────────────────────────────────────────────────────
    def _save(self):
        name = self._get(self.e_name)
        addr = self._get(self.e_addr)
        if not name:
            messagebox.showerror("Validation", "Customer Name is required."); return
        if not addr:
            messagebox.showerror("Validation", "Address is required."); return

        c = Customer(
            customer_id=self._editing_id,
            customer_name=name,
            customer_address=addr,
            contact_person=self._get(self.e_contact),
            phone_number=self._get(self.e_phone),
            email=self._get(self.e_email),
            gst_number=self._get(self.e_gst),
        )

        try:
            if self._editing_id is None:
                self.main_window.customer_repo.create(c)
                messagebox.showinfo("Saved", f"Customer '{name}' added successfully.")
            else:
                self.main_window.customer_repo.update(c)
                messagebox.showinfo("Saved", f"Customer '{name}' updated successfully.")
            self._clear()
            self._load_list()
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _delete(self):
        if self._editing_id is None: return
        if not messagebox.askyesno("Confirm",
                                   "Deactivate this customer?\n"
                                   "(They will not appear in docket dropdowns)"):
            return
        self.main_window.customer_repo.delete(self._editing_id, soft=True)
        messagebox.showinfo("Done", "Customer deactivated.")
        self._clear(); self._load_list()

    def _restore(self):
        if self._editing_id is None: return
        self.main_window.customer_repo.db.execute_update(
            "UPDATE customers SET is_active=1, updated_at=CURRENT_TIMESTAMP WHERE customer_id=?",
            (self._editing_id,))
        messagebox.showinfo("Done", "Customer restored to active.")
        self._clear(); self._load_list()

    def _quick_delete(self, customer_id: int):
        if not messagebox.askyesno("Confirm", "Deactivate this customer?"): return
        self.main_window.customer_repo.delete(customer_id, soft=True)
        self._load_list()

    def _quick_restore(self, customer_id: int):
        self.main_window.customer_repo.db.execute_update(
            "UPDATE customers SET is_active=1, updated_at=CURRENT_TIMESTAMP WHERE customer_id=?",
            (customer_id,))
        self._load_list()

    def _quick_hard_delete(self, customer_id: int, customer_name: str):
        from tkinter import messagebox as mb
        if not mb.askyesno(
            "⚠ Permanent Delete",
            f"PERMANENTLY delete customer:\n'{customer_name}'?\n\n"
            "All dockets linked to this customer will become orphaned.\n"
            "Tip: Use Deactivate to safely hide instead.",
            icon="warning"
        ): return
        try:
            self.main_window.customer_repo.delete(customer_id, soft=False)
            mb.showinfo("Deleted", f"Customer '{customer_name}' permanently deleted.")
            if self._editing_id == customer_id:
                self._clear()
            self._load_list()
        except Exception as ex:
            mb.showerror("Error", f"Could not delete: {ex}")
