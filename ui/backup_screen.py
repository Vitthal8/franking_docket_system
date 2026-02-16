"""
Backup & Restore Screen
- One-click database backup to zip
- Restore from zip
- List existing backups with timestamps and size
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
import os
import shutil
import zipfile
from datetime import datetime
from pathlib import Path


BACKUP_DIR = Path("backups")


class BackupScreen(ctk.CTkFrame):

    def __init__(self, parent, main_window):
        super().__init__(parent)
        self.main_window = main_window
        self.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        BACKUP_DIR.mkdir(exist_ok=True)
        self._build_ui()
        self._refresh_list()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        ctk.CTkLabel(
            self, text="🗄️  Database Backup & Restore",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=(14, 6), sticky="w")

        # ── Action buttons ────────────────────────────────────────────────────
        act = ctk.CTkFrame(self)
        act.grid(row=1, column=0, sticky="ew", padx=20, pady=6)

        ctk.CTkButton(
            act, text="💾  Create Backup Now",
            command=self._backup,
            height=42, width=200,
            fg_color="#2e7d32", hover_color="#1b5e20",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=0, column=0, padx=14, pady=12)

        ctk.CTkButton(
            act, text="📂  Restore from File…",
            command=self._restore_from_file,
            height=42, width=200,
            fg_color="#1565c0", hover_color="#0d47a1",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=0, column=1, padx=8, pady=12)

        ctk.CTkButton(
            act, text="📁  Open Backup Folder",
            command=self._open_folder,
            height=42, width=200,
            fg_color="#607d8b", hover_color="#455a64",
        ).grid(row=0, column=2, padx=8, pady=12)

        ctk.CTkButton(
            act, text="🔄  Refresh List",
            command=self._refresh_list,
            height=42, width=140,
            fg_color="#37474f", hover_color="#263238",
        ).grid(row=0, column=3, padx=8, pady=12)

        # ── Info label ────────────────────────────────────────────────────────
        info = ctk.CTkFrame(self, fg_color="#fff9c4", corner_radius=6)
        info.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 4))
        ctk.CTkLabel(
            info,
            text="⚠  Restoring will OVERWRITE the current database. "
                 "Create a backup before restoring!  "
                 "Backups are saved as ZIP files in the 'backups/' folder.",
            font=ctk.CTkFont(size=11), text_color="#795548",
        ).grid(row=0, column=0, padx=14, pady=8, sticky="w")

        # ── Backup list ───────────────────────────────────────────────────────
        ctk.CTkLabel(
            self, text="Existing Backups",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=3, column=0, padx=20, pady=(10, 2), sticky="w")

        self.list_frame = ctk.CTkScrollableFrame(self, height=380)
        self.list_frame.grid(row=4, column=0, sticky="nsew", padx=20, pady=(0, 14))
        self.grid_rowconfigure(4, weight=1)

    # ── Refresh backup list ───────────────────────────────────────────────────
    def _refresh_list(self):
        for w in self.list_frame.winfo_children():
            w.destroy()

        backups = sorted(BACKUP_DIR.glob("*.zip"), reverse=True)

        if not backups:
            ctk.CTkLabel(
                self.list_frame,
                text="No backups yet. Click 'Create Backup Now' to make one.",
                text_color="gray", font=ctk.CTkFont(size=13),
            ).pack(padx=20, pady=20)
            return

        # Header
        hdr = ctk.CTkFrame(self.list_frame)
        hdr.pack(fill="x", padx=2, pady=(0, 2))
        for i, (h, w) in enumerate(zip(
            ["Backup File", "Date/Time", "Size", "Restore", "Delete"],
            [320, 180, 100, 100, 90]
        )):
            ctk.CTkLabel(hdr, text=h, font=ctk.CTkFont(weight="bold"),
                         width=w, anchor="w"
                         ).grid(row=0, column=i, padx=4, pady=5)

        for i, bp in enumerate(backups):
            try:
                mtime = datetime.fromtimestamp(bp.stat().st_mtime)
                size_kb = bp.stat().st_size / 1024
            except Exception:
                mtime = datetime.now(); size_kb = 0

            bg = "#f0f4ff" if i % 2 == 0 else "#ffffff"
            row = ctk.CTkFrame(self.list_frame, fg_color=bg)
            row.pack(fill="x", padx=2, pady=1)

            ctk.CTkLabel(row, text=bp.name, width=320, anchor="w",
                         font=ctk.CTkFont(size=11)
                         ).grid(row=0, column=0, padx=4, pady=4)
            ctk.CTkLabel(row, text=mtime.strftime("%d-%b-%Y  %I:%M %p"),
                         width=180, anchor="w", font=ctk.CTkFont(size=11)
                         ).grid(row=0, column=1, padx=4, pady=4)
            ctk.CTkLabel(row, text=f"{size_kb:.1f} KB",
                         width=100, anchor="center", font=ctk.CTkFont(size=11)
                         ).grid(row=0, column=2, padx=4, pady=4)
            ctk.CTkButton(
                row, text="♻ Restore", width=95,
                fg_color="#1565c0", hover_color="#0d47a1",
                command=lambda p=bp: self._restore(p)
            ).grid(row=0, column=3, padx=4, pady=4)
            ctk.CTkButton(
                row, text="🗑 Delete", width=80,
                fg_color="#c62828", hover_color="#b71c1c",
                command=lambda p=bp: self._delete_backup(p)
            ).grid(row=0, column=4, padx=4, pady=4)

    # ── Backup ────────────────────────────────────────────────────────────────
    def _backup(self):
        db_path = Path(self.main_window.db.db_path)
        if not db_path.exists():
            messagebox.showerror("Error", f"Database file not found: {db_path}"); return

        ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = BACKUP_DIR / f"franking_backup_{ts}.zip"

        try:
            # Close and flush DB
            self.main_window.db.conn.commit()

            with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.write(db_path, db_path.name)
                # Also backup any config if needed
                meta = {
                    "created_at": datetime.now().isoformat(),
                    "db_file":    db_path.name,
                    "app":        "India Post Franking Docket Management System",
                }
                import json
                zf.writestr("backup_meta.json", json.dumps(meta, indent=2))

            size_kb = dest.stat().st_size / 1024
            messagebox.showinfo(
                "✅ Backup Created",
                f"Backup saved successfully!\n\n"
                f"File: {dest.name}\n"
                f"Size: {size_kb:.1f} KB\n"
                f"Location: {dest.resolve()}"
            )
            self._refresh_list()

        except Exception as ex:
            messagebox.showerror("Backup Failed", str(ex))

    # ── Restore from zip file picker ──────────────────────────────────────────
    def _restore_from_file(self):
        path = filedialog.askopenfilename(
            title="Select Backup ZIP",
            filetypes=[("ZIP backups", "*.zip"), ("All files", "*.*")],
            initialdir=str(BACKUP_DIR.resolve()),
        )
        if path:
            self._restore(Path(path))

    # ── Restore ───────────────────────────────────────────────────────────────
    def _restore(self, backup_path: Path):
        if not messagebox.askyesno(
            "⚠ Confirm Restore",
            f"Restore database from:\n{backup_path.name}\n\n"
            "This will OVERWRITE the current database!\n"
            "All data not in this backup will be lost.\n\n"
            "Are you sure?"
        ): return

        db_path = Path(self.main_window.db.db_path)

        try:
            # First auto-backup current state
            ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
            auto = BACKUP_DIR / f"pre_restore_backup_{ts}.zip"
            if db_path.exists():
                self.main_window.db.conn.commit()
                with zipfile.ZipFile(auto, "w", zipfile.ZIP_DEFLATED) as zf:
                    zf.write(db_path, db_path.name)

            # Close DB connection
            self.main_window.db.close()

            # Extract the backup
            with zipfile.ZipFile(backup_path, "r") as zf:
                names = [n for n in zf.namelist() if n.endswith(".db")]
                if not names:
                    messagebox.showerror("Error", "No .db file found in backup ZIP.")
                    return
                zf.extract(names[0], db_path.parent)
                # Rename if needed
                extracted = db_path.parent / names[0]
                if extracted != db_path:
                    if db_path.exists(): db_path.unlink()
                    extracted.rename(db_path)

            messagebox.showinfo(
                "✅ Restored",
                f"Database restored from:\n{backup_path.name}\n\n"
                f"Auto-backup of previous state saved as:\n{auto.name}\n\n"
                "⚠ Please RESTART the application for changes to take effect."
            )
            self._refresh_list()

        except Exception as ex:
            messagebox.showerror("Restore Failed", str(ex))

    # ── Delete backup file ────────────────────────────────────────────────────
    def _delete_backup(self, path: Path):
        if not messagebox.askyesno("Confirm", f"Delete backup file?\n{path.name}"): return
        try:
            path.unlink()
            self._refresh_list()
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    # ── Open folder ───────────────────────────────────────────────────────────
    def _open_folder(self):
        import platform, subprocess
        folder = str(BACKUP_DIR.resolve())
        if platform.system() == "Darwin":
            subprocess.call(["open", folder])
        elif platform.system() == "Windows":
            os.startfile(folder)
        else:
            subprocess.call(["xdg-open", folder])
