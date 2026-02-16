"""
Operator Login Screen
- Simple PIN-based login (4-6 digits)
- Operators stored in DB
- Default admin PIN: 1234 (must change on first run)
- On success, launches MainWindow
"""

import customtkinter as ctk
from tkinter import messagebox
import sqlite3
import hashlib
import os
from pathlib import Path


DB_PATH = "database/franking.db"


def _hash(pin: str) -> str:
    return hashlib.sha256(pin.encode()).hexdigest()


def _ensure_operators_table(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS operators (
            operator_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT    NOT NULL,
            pin_hash      TEXT    NOT NULL,
            role          TEXT    DEFAULT 'operator',
            is_active     INTEGER DEFAULT 1,
            created_at    TEXT    DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Seed default admin if table is empty
    cur = conn.execute("SELECT COUNT(*) FROM operators")
    if cur.fetchone()[0] == 0:
        conn.execute(
            "INSERT INTO operators (name, pin_hash, role) VALUES (?,?,?)",
            ("Admin", _hash("1234"), "admin")
        )
    conn.commit()


class LoginWindow(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title("India Post — Franking System Login")
        self.geometry("440x520")
        self.resizable(False, False)

        # Ensure DB dir
        Path("database").mkdir(exist_ok=True)
        self._conn = sqlite3.connect(DB_PATH)
        _ensure_operators_table(self._conn)

        self._build_ui()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        self.configure(fg_color="#1a237e")

        ctk.CTkLabel(
            self, text="📮", font=ctk.CTkFont(size=52),
        ).pack(pady=(40, 4))

        ctk.CTkLabel(
            self, text="India Post",
            font=ctk.CTkFont(size=22, weight="bold"), text_color="white",
        ).pack()

        ctk.CTkLabel(
            self, text="Franking Docket Management System",
            font=ctk.CTkFont(size=12), text_color="#90caf9",
        ).pack(pady=(2, 24))

        card = ctk.CTkFrame(self, fg_color="white", corner_radius=14, width=340)
        card.pack(padx=40, pady=4, fill="x")

        ctk.CTkLabel(card, text="Operator Login",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color="#1a237e"
                     ).pack(pady=(20, 8))

        ctk.CTkLabel(card, text="Operator Name:", anchor="w",
                     font=ctk.CTkFont(size=12, weight="bold")
                     ).pack(padx=28, fill="x")

        # Operator dropdown
        operators = self._get_operators()
        self._op_map = {o[1]: o[0] for o in operators}
        op_names = [o[1] for o in operators] if operators else ["No operators"]
        self.op_var = ctk.StringVar(value=op_names[0])
        ctk.CTkOptionMenu(card, variable=self.op_var, values=op_names, width=280
                          ).pack(padx=28, pady=(2, 10), fill="x")

        ctk.CTkLabel(card, text="PIN:", anchor="w",
                     font=ctk.CTkFont(size=12, weight="bold")
                     ).pack(padx=28, fill="x")
        self.pin_entry = ctk.CTkEntry(card, show="●", width=280, height=38)
        self.pin_entry.pack(padx=28, pady=(2, 18), fill="x")
        self.pin_entry.bind("<Return>", lambda _: self._login())

        self.err_lbl = ctk.CTkLabel(card, text="", text_color="#c62828",
                                     font=ctk.CTkFont(size=11))
        self.err_lbl.pack()

        ctk.CTkButton(
            card, text="🔓  Login", command=self._login,
            height=42, width=280, fg_color="#1a237e", hover_color="#0d47a1",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(padx=28, pady=(4, 20), fill="x")

        ctk.CTkLabel(
            self, text="Default Admin PIN: 1234  (change in Operators manager)",
            font=ctk.CTkFont(size=9), text_color="#90caf9",
        ).pack(pady=8)

    def _get_operators(self):
        cur = self._conn.execute(
            "SELECT operator_id, name FROM operators WHERE is_active=1 ORDER BY name")
        return cur.fetchall()

    def _login(self):
        op_name = self.op_var.get()
        pin     = self.pin_entry.get().strip()

        if not pin:
            self.err_lbl.configure(text="Please enter your PIN."); return

        op_id = self._op_map.get(op_name)
        if op_id is None:
            self.err_lbl.configure(text="Unknown operator."); return

        row = self._conn.execute(
            "SELECT pin_hash FROM operators WHERE operator_id=? AND is_active=1",
            (op_id,)).fetchone()

        if row and row[0] == _hash(pin):
            self._conn.close()
            self._launch_main(op_name, op_id)
        else:
            self.pin_entry.delete(0, "end")
            self.err_lbl.configure(text="❌ Incorrect PIN. Please try again.")

    def _launch_main(self, op_name: str, op_id: int):
        self.destroy()
        from ui.main_window import MainWindow
        app = MainWindow(operator_name=op_name, operator_id=op_id)
        app.mainloop()


class OperatorManager(ctk.CTkFrame):
    """Manage operators — add/edit/deactivate. Accessible from main window settings."""

    def __init__(self, parent, main_window):
        super().__init__(parent)
        self.main_window = main_window
        self.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._editing_id = None
        self._build()
        self._load()

    def _build(self):
        ctk.CTkLabel(self, text="👤  Operator Manager",
                     font=ctk.CTkFont(size=20, weight="bold")
                     ).grid(row=0, column=0, padx=20, pady=(14,6), sticky="w")

        form = ctk.CTkFrame(self)
        form.grid(row=1, column=0, sticky="ew", padx=20, pady=4)

        ctk.CTkLabel(form, text="Name:", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=0, padx=10, pady=10)
        self.name_e = ctk.CTkEntry(form, width=180)
        self.name_e.grid(row=0, column=1, padx=6, pady=10)

        ctk.CTkLabel(form, text="PIN (4-8 digits):", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=2, padx=10)
        self.pin_e = ctk.CTkEntry(form, width=120, show="●")
        self.pin_e.grid(row=0, column=3, padx=6, pady=10)

        ctk.CTkLabel(form, text="Role:", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=4, padx=10)
        self.role_var = ctk.StringVar(value="operator")
        ctk.CTkOptionMenu(form, variable=self.role_var,
                          values=["operator","supervisor","admin"], width=120
                          ).grid(row=0, column=5, padx=6, pady=10)

        ctk.CTkButton(form, text="💾 Save", command=self._save,
                      fg_color="#2e7d32", hover_color="#1b5e20", width=90
                      ).grid(row=0, column=6, padx=6)
        ctk.CTkButton(form, text="✖ Clear", command=self._clear,
                      fg_color="#607d8b", hover_color="#455a64", width=80
                      ).grid(row=0, column=7, padx=6)

        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=4)

    def _load(self):
        for w in self.list_frame.winfo_children(): w.destroy()
        db = self.main_window.db
        rows = db.execute_query(
            "SELECT operator_id, name, role, is_active, created_at FROM operators ORDER BY name")

        hdr = ctk.CTkFrame(self.list_frame)
        hdr.pack(fill="x", pady=(0,2))
        for i,(h,w) in enumerate(zip(["ID","Name","Role","Status","Created","","",""],
                                      [50,200,100,80,160,70,80,80])):
            ctk.CTkLabel(hdr,text=h,font=ctk.CTkFont(weight="bold"),width=w,anchor="w"
                         ).grid(row=0,column=i,padx=3,pady=4)

        for op in rows:
            bg = "#f0f4ff" if op['is_active'] else "#ffe0e0"
            row = ctk.CTkFrame(self.list_frame, fg_color=bg)
            row.pack(fill="x", pady=1)
            for i,(v,w) in enumerate(zip(
                [str(op['operator_id']), op['name'], op['role'],
                 "Active" if op['is_active'] else "Inactive", op['created_at'][:10]],
                [50,200,100,80,160]
            )):
                ctk.CTkLabel(row,text=v,width=w,anchor="w",font=ctk.CTkFont(size=11)
                             ).grid(row=0,column=i,padx=3,pady=3)
            ctk.CTkButton(row, text="✏ Edit", width=65, fg_color="#1565c0",
                          command=lambda o=op: self._load_edit(o)
                          ).grid(row=0,column=5,padx=3,pady=3)
            if op['is_active']:
                ctk.CTkButton(row, text="Deact", width=75, fg_color="#e65100",
                              command=lambda oid=op['operator_id']: self._toggle(oid,0)
                              ).grid(row=0,column=6,padx=3,pady=3)
            else:
                ctk.CTkButton(row, text="Restore", width=75, fg_color="#2e7d32",
                              command=lambda oid=op['operator_id']: self._toggle(oid,1)
                              ).grid(row=0,column=6,padx=3,pady=3)
            ctk.CTkButton(row, text="Reset PIN", width=78, fg_color="#7b1fa2",
                          command=lambda oid=op['operator_id'],nm=op['name']: self._reset_pin(oid,nm)
                          ).grid(row=0,column=7,padx=3,pady=3)

    def _load_edit(self, op):
        self._editing_id = op['operator_id']
        self.name_e.delete(0,"end"); self.name_e.insert(0, op['name'])
        self.role_var.set(op['role'])
        self.pin_e.delete(0,"end")

    def _clear(self):
        self._editing_id = None
        self.name_e.delete(0,"end"); self.pin_e.delete(0,"end")
        self.role_var.set("operator")

    def _save(self):
        name = self.name_e.get().strip()
        pin  = self.pin_e.get().strip()
        role = self.role_var.get()
        if not name:
            messagebox.showerror("Error","Name required."); return
        db = self.main_window.db
        if self._editing_id is None:
            if not pin or not pin.isdigit() or not (4 <= len(pin) <= 8):
                messagebox.showerror("Error","PIN must be 4-8 digits."); return
            db.execute_update(
                "INSERT INTO operators (name,pin_hash,role) VALUES (?,?,?)",
                (name, _hash(pin), role))
            messagebox.showinfo("Saved", f"Operator '{name}' added.")
        else:
            if pin:
                if not pin.isdigit() or not (4 <= len(pin) <= 8):
                    messagebox.showerror("Error","PIN must be 4-8 digits."); return
                db.execute_update(
                    "UPDATE operators SET name=?,role=?,pin_hash=? WHERE operator_id=?",
                    (name, role, _hash(pin), self._editing_id))
            else:
                db.execute_update(
                    "UPDATE operators SET name=?,role=? WHERE operator_id=?",
                    (name, role, self._editing_id))
            messagebox.showinfo("Saved", f"Operator '{name}' updated.")
        self._clear(); self._load()

    def _toggle(self, op_id, active):
        self.main_window.db.execute_update(
            "UPDATE operators SET is_active=? WHERE operator_id=?", (active, op_id))
        self._load()

    def _reset_pin(self, op_id, name):
        new_pin = "1234"
        self.main_window.db.execute_update(
            "UPDATE operators SET pin_hash=? WHERE operator_id=?",
            (_hash(new_pin), op_id))
        messagebox.showinfo("PIN Reset", f"PIN for '{name}' reset to: {new_pin}")
        self._load()
