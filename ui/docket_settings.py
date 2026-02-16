"""
Docket Settings Screen
Full control over:
  - Docket number format (sequential number, prefix, padding)
  - All PDF text labels (ANNEXURE-B/C headers, certificate text, To line)
  - Page margins (mm)
  - Font sizes (pt)
  - Article table column widths (mm)
  - Show/hide optional columns (SGST, CGST, GST Round Off)
"""

import customtkinter as ctk
from tkinter import messagebox


class DocketSettingsScreen(ctk.CTkFrame):

    TAB_COLORS = {
        "Docket No":   "#1565c0",
        "Text Labels": "#4a148c",
        "Page Layout": "#2e7d32",
        "Columns":     "#e65100",
    }

    def __init__(self, parent, main_window):
        super().__init__(parent)
        self.main_window = main_window
        self.s = main_window.settings          # SettingsManager instance
        self.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._entries = {}                     # key → widget (Entry or CTkSwitch)
        self._build()
        self._load()

    # ── Build ─────────────────────────────────────────────────────────────────
    def _build(self):
        # Title bar
        title_row = ctk.CTkFrame(self, fg_color="#263238", corner_radius=0)
        title_row.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(
            title_row,
            text="⚙️  Docket & PDF Settings",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="white",
        ).pack(side="left", padx=20, pady=12)

        save_btn = ctk.CTkButton(
            title_row, text="💾  Save All Settings",
            command=self._save,
            fg_color="#2e7d32", hover_color="#1b5e20",
            height=36, width=180,
        )
        save_btn.pack(side="right", padx=20, pady=8)

        reset_btn = ctk.CTkButton(
            title_row, text="↺ Reset Defaults",
            command=self._reset_defaults,
            fg_color="#607d8b", hover_color="#455a64",
            height=36, width=150,
        )
        reset_btn.pack(side="right", padx=4, pady=8)

        # Tab bar
        tab_bar = ctk.CTkFrame(self, fg_color="#37474f", corner_radius=0, height=44)
        tab_bar.grid(row=1, column=0, sticky="ew")
        self._tab_btns = {}
        self._active_tab = ctk.StringVar(value="Docket No")

        for tab_name in self.TAB_COLORS:
            b = ctk.CTkButton(
                tab_bar,
                text=tab_name,
                command=lambda t=tab_name: self._switch_tab(t),
                fg_color="transparent",
                hover_color=self.TAB_COLORS[tab_name],
                height=44, width=140,
                corner_radius=0,
                font=ctk.CTkFont(size=13, weight="bold"),
            )
            b.pack(side="left", padx=0)
            self._tab_btns[tab_name] = b

        # Content area (scrollable)
        self.content = ctk.CTkScrollableFrame(self)
        self.content.grid(row=2, column=0, sticky="nsew", padx=0, pady=0)
        self.content.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Build all tab panels
        self._panels = {}
        self._panels["Docket No"]   = self._build_docket_no_panel()
        self._panels["Text Labels"] = self._build_text_labels_panel()
        self._panels["Page Layout"] = self._build_page_layout_panel()
        self._panels["Columns"]     = self._build_columns_panel()

        self._switch_tab("Docket No")

    def _switch_tab(self, tab_name):
        self._active_tab.set(tab_name)
        for name, panel in self._panels.items():
            if name == tab_name:
                panel.grid(row=0, column=0, sticky="ew", padx=20, pady=14)
                self._tab_btns[name].configure(fg_color=self.TAB_COLORS[name])
            else:
                panel.grid_remove()
                self._tab_btns[name].configure(fg_color="transparent")

    # ── PANEL: Docket No ──────────────────────────────────────────────────────
    def _build_docket_no_panel(self):
        panel = ctk.CTkFrame(self.content)
        self._section(panel, "🔢  Docket Number Format", 0)

        info = ctk.CTkFrame(panel, fg_color="#e3f2fd", corner_radius=8)
        info.grid(row=1, column=0, columnspan=4, sticky="ew", padx=8, pady=(0,10))
        ctk.CTkLabel(
            info,
            text="ℹ  Docket number is a plain sequential integer. "
                 "Set the next number, add an optional prefix, and choose zero-padding.",
            font=ctk.CTkFont(size=11), text_color="#1a237e", wraplength=700,
        ).pack(padx=12, pady=8)

        row = 2
        row = self._field(panel, row, "next_docket_no",    "Next Docket Number:",   "e.g. 552")
        row = self._field(panel, row, "docket_no_prefix",  "Prefix (optional):",    "e.g. D- or leave blank")
        row = self._field(panel, row, "docket_no_padding", "Zero-padding digits:",  "0=none, 3=001, 4=0001, 5=00001")

        # Live preview
        self._preview_lbl = ctk.CTkLabel(
            panel, text="Preview: 552",
            font=ctk.CTkFont(size=16, weight="bold"), text_color="#1b5e20")
        self._preview_lbl.grid(row=row, column=0, columnspan=4, pady=(8,4))
        row += 1

        # Wire preview update
        for key in ["next_docket_no", "docket_no_prefix", "docket_no_padding"]:
            self._entries[key].bind("<KeyRelease>", lambda _e: self._update_preview())

        return panel

    def _update_preview(self):
        try:
            num     = int(self._entries["next_docket_no"].get() or "1")
            prefix  = self._entries["docket_no_prefix"].get()
            padding = int(self._entries["docket_no_padding"].get() or "0")
            ns      = str(num).zfill(padding) if padding > 0 else str(num)
            self._preview_lbl.configure(text=f"Preview: {prefix}{ns}")
        except: pass

    # ── PANEL: Text Labels ─────────────────────────────────────────────────────
    def _build_text_labels_panel(self):
        panel = ctk.CTkFrame(self.content)

        self._section(panel, "📄  ANNEXURE-B Text", 0)
        row = 1
        row = self._field(panel, row, "annexure_b_title",    "ANNEXURE-B Title:",    width=400)
        row = self._field(panel, row, "annexure_b_subtitle", "Subtitle text:",       width=600)
        row = self._field(panel, row, "to_line",             "To, The ... (post office):", width=400)
        row = self._field(panel, row, "cert_rule_text",      "Certificate heading:", width=500)
        row = self._text_area(panel, row, "cert_body_text",  "Certificate body text:")

        self._section(panel, "📋  ANNEXURE-C Text", row); row += 1
        row = self._field(panel, row, "annexure_c_dept",     "Dept header:",         width=400)
        row = self._field(panel, row, "annexure_c_subtitle", "Subtitle:",            width=400)
        row = self._text_area(panel, row, "annexure_c_certify", "Certify text:")

        return panel

    # ── PANEL: Page Layout ────────────────────────────────────────────────────
    def _build_page_layout_panel(self):
        panel = ctk.CTkFrame(self.content)

        self._section(panel, "📐  Page Margins (mm)", 0)
        row = 1
        row = self._field(panel, row, "margin_top",    "Top margin (mm):",    width=120)
        row = self._field(panel, row, "margin_bottom", "Bottom margin (mm):", width=120)
        row = self._field(panel, row, "margin_left",   "Left margin (mm):",   width=120)
        row = self._field(panel, row, "margin_right",  "Right margin (mm):",  width=120)

        self._section(panel, "🔤  Font Sizes (pt)", row); row += 1
        row = self._field(panel, row, "font_title",  "Title font size (pt):", width=120)
        row = self._field(panel, row, "font_normal", "Normal text (pt):",     width=120)
        row = self._field(panel, row, "font_small",  "Small text (pt):",      width=120)
        row = self._field(panel, row, "font_table",  "Table text (pt):",      width=120)

        return panel

    # ── PANEL: Columns ────────────────────────────────────────────────────────
    def _build_columns_panel(self):
        panel = ctk.CTkFrame(self.content)

        self._section(panel, "📊  Article Table Column Widths (mm)", 0)
        ctk.CTkLabel(
            panel,
            text="Adjust width of each column in the ANNEXURE-B article table. Total should fit within page width minus margins.",
            font=ctk.CTkFont(size=11), text_color="#546e7a", wraplength=700,
        ).grid(row=1, column=0, columnspan=4, padx=8, sticky="w")

        col_defs = [
            ("col_frank",    "Frank Value width:"),
            ("col_weight",   "Weight column:"),
            ("col_noart",    "No. of Articles:"),
            ("col_netval",   "Net Value:"),
            ("col_netpost",  "Net Postage:"),
            ("col_sgst",     "SGST column:"),
            ("col_cgst",     "CGST column:"),
            ("col_gstround", "GST Round Off:"),
            ("col_totgst",   "Total GST:"),
            ("col_totval",   "Total Value:"),
            ("col_mailtype", "Type of Mail:"),
        ]
        row = 2
        for key, label in col_defs:
            row = self._field(panel, row, key, label, width=120, suffix="mm")

        self._section(panel, "👁  Show / Hide Columns", row); row += 1
        for key, label in [
            ("show_sgst",    "Show SGST column"),
            ("show_cgst",    "Show CGST column"),
            ("show_gstround","Show GST Round Off column"),
        ]:
            sw = ctk.CTkSwitch(panel, text=label, font=ctk.CTkFont(size=12))
            sw.grid(row=row, column=0, columnspan=2, padx=16, pady=6, sticky="w")
            self._entries[key] = sw
            row += 1

        return panel

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _section(self, parent, title, row):
        ctk.CTkLabel(
            parent, text=title,
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=row, column=0, columnspan=4, padx=8, pady=(16, 4), sticky="w")

    def _field(self, parent, row, key, label, placeholder="", width=280, suffix=None):
        ctk.CTkLabel(parent, text=label, font=ctk.CTkFont(size=12)
                     ).grid(row=row, column=0, padx=(16, 8), pady=6, sticky="w")
        e = ctk.CTkEntry(parent, width=width, placeholder_text=placeholder)
        e.grid(row=row, column=1, padx=4, pady=6, sticky="w")
        if suffix:
            ctk.CTkLabel(parent, text=suffix, font=ctk.CTkFont(size=11),
                         text_color="gray").grid(row=row, column=2, padx=4)
        self._entries[key] = e
        return row + 1

    def _text_area(self, parent, row, key, label):
        ctk.CTkLabel(parent, text=label, font=ctk.CTkFont(size=12)
                     ).grid(row=row, column=0, padx=(16, 8), pady=6, sticky="nw")
        ta = ctk.CTkTextbox(parent, width=620, height=72)
        ta.grid(row=row, column=1, columnspan=3, padx=4, pady=6, sticky="w")
        self._entries[key] = ta
        return row + 1

    # ── Load / Save ───────────────────────────────────────────────────────────
    def _load(self):
        cfg = self.s.get_all()
        for key, widget in self._entries.items():
            val = cfg.get(key, "")
            if isinstance(widget, ctk.CTkSwitch):
                if val == "1":
                    widget.select()
                else:
                    widget.deselect()
            elif isinstance(widget, ctk.CTkTextbox):
                widget.delete("1.0", "end")
                widget.insert("1.0", val)
            else:
                widget.delete(0, "end")
                widget.insert(0, val)
        self._update_preview()

    def _save(self):
        pairs = {}
        errors = []
        numeric_keys = {
            "next_docket_no", "docket_no_padding",
            "margin_top", "margin_bottom", "margin_left", "margin_right",
            "font_title", "font_normal", "font_small", "font_table",
            "col_frank", "col_weight", "col_noart", "col_netval", "col_netpost",
            "col_sgst", "col_cgst", "col_gstround", "col_totgst", "col_totval", "col_mailtype",
        }
        for key, widget in self._entries.items():
            if isinstance(widget, ctk.CTkSwitch):
                val = "1" if widget.get() else "0"
            elif isinstance(widget, ctk.CTkTextbox):
                val = widget.get("1.0", "end").strip()
            else:
                val = widget.get().strip()

            if key in numeric_keys:
                try:
                    float(val)
                except ValueError:
                    errors.append(f"'{key}' must be a number (got '{val}')")
                    continue

            pairs[key] = val

        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return

        self.s.set_many(pairs)

        # Reload pdf_generator with new settings
        self.main_window.refresh_pdf_generator()

        messagebox.showinfo("✅ Saved",
            "All settings saved.\n\n"
            "PDF format will use new settings from next docket onwards.\n"
            "Docket numbering starts from the 'Next Docket Number' you set.")

    def _reset_defaults(self):
        if not messagebox.askyesno("Reset Defaults",
                "Reset ALL settings to factory defaults?\n"
                "This will NOT reset the docket counter."):
            return

        defaults = {
            "docket_no_prefix": "", "docket_no_padding": "0",
            "annexure_b_title": "ANNEXURE-B",
            "annexure_b_subtitle": "(To accompany each consignment of franking of postal article tenders for dispatch)",
            "to_line": "S.S.M. VASHI-400703",
            "cert_rule_text": "Certificate under rule 6(b)Of condition for using franking Machine .",
            "cert_body_text": "We hereby Certify that the party mentioned heretioned hereunder is our genuine client and that the franking of articles done by us is bundle transaction of our side client.",
            "annexure_c_dept": "DEPARTMENT OF POSTS",
            "annexure_c_subtitle": "FRANKING MACHINE DAILY DOCKETS",
            "annexure_c_certify": "I certify that at the close of Business today, mater reading of the machine relating to the window ticket mentioned is as show below:",
            "margin_top": "10", "margin_bottom": "10",
            "margin_left": "12", "margin_right": "12",
            "font_title": "10", "font_normal": "8",
            "font_small": "7",  "font_table": "7",
            "col_frank": "16",  "col_weight": "19", "col_noart": "15",
            "col_netval": "18", "col_netpost": "20",
            "col_sgst": "15",   "col_cgst": "15",   "col_gstround": "18",
            "col_totgst": "18", "col_totval": "19", "col_mailtype": "27",
            "show_sgst": "1",   "show_cgst": "1",   "show_gstround": "1",
        }
        self.s.set_many(defaults)
        self._load()
        self.main_window.refresh_pdf_generator()
        messagebox.showinfo("Reset", "All settings reset to defaults.")
