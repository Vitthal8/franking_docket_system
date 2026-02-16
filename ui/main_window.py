"""
Main application window
"""

import customtkinter as ctk
from datetime import date
from tkinter import messagebox
import os

from config.database import Database
from config.gst_rules import GSTRules
from services.docket_service import DocketService
from services.pdf_generator import PDFGenerator
from models.customer import CustomerRepository
from models.machine import FrankingMachineRepository


# Set appearance and theme
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class MainWindow(ctk.CTk):
    """Main application window"""
    
    def __init__(self, operator_name: str = "Admin", operator_id: int = 1):
        super().__init__()
        self.operator_name = operator_name
        self.operator_id   = operator_id
        
        # Window configuration
        self.title("India Post Franking Docket Management System")
        self.geometry("1400x900")
        
        # Initialize database and services
        self.db = Database()
        GSTRules.set_db(self.db)          # ← wire rates to DB
        self.docket_service = DocketService(self.db)
        self.pdf_generator = PDFGenerator()
        self.customer_repo = CustomerRepository(self.db)
        self.machine_repo = FrankingMachineRepository(self.db)
        
        # Auto-backup on startup (once per day)
        self._auto_backup()

        # Configure grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Create sidebar
        self.create_sidebar()
        
        # Create main content area
        self.main_frame = ctk.CTkFrame(self, corner_radius=0)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        
        # Show docket entry by default
        self.show_docket_entry()
    
    def create_sidebar(self):
        """Create sidebar navigation"""
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(10, weight=1)
        
        # Logo/Title
        logo = ctk.CTkLabel(
            self.sidebar,
            text=f"📮 India Post\nFranking System\n👤 {self.operator_name}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=("#1a237e", "#1a237e")
        )
        logo.grid(row=0, column=0, padx=20, pady=20)
        
        # Daily count display
        today_count = self.docket_service.get_daily_docket_count()
        self.count_label = ctk.CTkLabel(
            self.sidebar,
            text=f"Today's Dockets: {today_count}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("#1b5e20", "#1b5e20")
        )
        self.count_label.grid(row=1, column=0, padx=20, pady=10)
        
        # Reprint last docket button
        self.btn_reprint = ctk.CTkButton(
            self.sidebar,
            text="🖨 Reprint Last",
            command=self.reprint_last_docket,
            height=34,
            fg_color="#546e7a", hover_color="#37474f"
        )
        self.btn_reprint.grid(row=1, column=0, padx=20, pady=(0, 4))

        # Navigation buttons
        btn_new_docket = ctk.CTkButton(
            self.sidebar,
            text="📝 New Docket",
            command=self.show_docket_entry,
            height=40
        )
        btn_new_docket.grid(row=2, column=0, padx=20, pady=10)
        
        btn_view_dockets = ctk.CTkButton(
            self.sidebar,
            text="📋 View Dockets",
            command=self.show_docket_list,
            height=40
        )
        btn_view_dockets.grid(row=3, column=0, padx=20, pady=10)
        
        btn_customers = ctk.CTkButton(
            self.sidebar,
            text="👥 Customers",
            command=self.show_customer_manager,
            height=40
        )
        btn_customers.grid(row=4, column=0, padx=20, pady=10)
        
        btn_machines = ctk.CTkButton(
            self.sidebar,
            text="🖨️ Machines",
            command=self.show_machine_manager,
            height=40
        )
        btn_machines.grid(row=5, column=0, padx=20, pady=10)

        btn_rates = ctk.CTkButton(
            self.sidebar,
            text="⚖️ Rates & Weights",
            command=self.show_rate_manager,
            height=40
        )
        btn_rates.grid(row=6, column=0, padx=20, pady=10)

        btn_reports = ctk.CTkButton(
            self.sidebar,
            text="📊 Reports",
            command=self.show_reports,
            height=40
        )
        btn_reports.grid(row=7, column=0, padx=20, pady=10)

        btn_backup = ctk.CTkButton(
            self.sidebar,
            text="🗄️ Backup / Restore",
            command=self.show_backup,
            height=40
        )
        btn_backup.grid(row=8, column=0, padx=20, pady=10)

        btn_operators = ctk.CTkButton(
            self.sidebar,
            text="👤 Operators",
            command=self.show_operators,
            height=40
        )
        btn_operators.grid(row=9, column=0, padx=20, pady=10)

        # Exit button at bottom
        btn_exit = ctk.CTkButton(
            self.sidebar,
            text="❌ Exit",
            command=self.quit_app,
            height=40,
            fg_color="gray"
        )
        btn_exit.grid(row=11, column=0, padx=20, pady=20)    
    def clear_main_frame(self):
        """Clear the main content area"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
    
    def refresh_daily_count(self):
        """Refresh the daily docket count display"""
        today_count = self.docket_service.get_daily_docket_count()
        self.count_label.configure(text=f"Today's Dockets: {today_count}")
    
    def show_docket_entry(self):
        """Show docket entry form"""
        self.clear_main_frame()
        from ui.docket_entry import DocketEntryForm
        DocketEntryForm(self.main_frame, self)
    
    def show_docket_list(self):
        """Show docket register with search/filter/delete."""
        self.clear_main_frame()
        from ui.docket_list import DocketList
        DocketList(self.main_frame, self)
    
    def view_docket(self, docket_id: int):
        """View and print a docket"""
        docket = self.docket_service.get_docket_with_details(docket_id)
        
        if not docket:
            messagebox.showerror("Error", "Docket not found")
            return
        
        # Generate PDF
        try:
            # Add daily count to PDF
            daily_count = self.docket_service.get_daily_docket_count(docket.docket_date)
            
            pdf_path = self.pdf_generator.generate_docket_pdf(docket)
            
            # Open PDF
            import platform
            import subprocess
            
            if platform.system() == 'Darwin':  # macOS
                subprocess.call(('open', pdf_path))
            elif platform.system() == 'Windows':
                os.startfile(pdf_path)
            else:  # Linux
                subprocess.call(('xdg-open', pdf_path))
            
            messagebox.showinfo("Success", f"PDF generated: {pdf_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {str(e)}")
    
    def show_customer_manager(self):
        """Show customer management"""
        self.clear_main_frame()
        from ui.customer_manager import CustomerManager
        CustomerManager(self.main_frame, self)
    
    def show_machine_manager(self):
        """Show machine management"""
        self.clear_main_frame()
        from ui.machine_manager import MachineManager
        MachineManager(self.main_frame, self)

    def show_rate_manager(self):
        """Show rate & weight management"""
        self.clear_main_frame()
        from ui.rate_manager import RateManager
        RateManager(self.main_frame, self)

    def show_reports(self):
        """Show full reports & analytics screen."""
        self.clear_main_frame()
        from ui.reports import ReportsScreen
        ReportsScreen(self.main_frame, self)
    
    def reprint_last_docket(self):
        """Reprint the most recently created docket."""
        rows = self.db.execute_query(
            "SELECT docket_id FROM dockets ORDER BY docket_id DESC LIMIT 1")
        if not rows:
            from tkinter import messagebox as mb
            mb.showwarning("No Dockets", "No dockets have been saved yet.")
            return
        self.view_docket(rows[0]['docket_id'])

    def _auto_backup(self):
        """Auto-backup DB once per day silently."""
        try:
            from pathlib import Path
            import zipfile, json
            from datetime import datetime
            backup_dir = Path("backups")
            backup_dir.mkdir(exist_ok=True)
            today_tag = datetime.now().strftime("%Y%m%d")
            existing = list(backup_dir.glob(f"auto_{today_tag}_*.zip"))
            if existing:
                return  # already backed up today
            db_path = Path(self.db.db_path)
            if not db_path.exists():
                return
            dest = backup_dir / f"auto_{today_tag}_{datetime.now().strftime('%H%M%S')}.zip"
            self.db.conn.commit()
            with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.write(db_path, db_path.name)
                zf.writestr("backup_meta.json", json.dumps({
                    "type": "auto", "created_at": datetime.now().isoformat()
                }))
            # Keep only last 30 auto-backups
            autos = sorted(backup_dir.glob("auto_*.zip"))
            for old_bk in autos[:-30]:
                old_bk.unlink(missing_ok=True)
        except Exception:
            pass  # never crash the app over a backup failure

    def show_operators(self):
        """Show operator management screen."""
        self.clear_main_frame()
        from ui.login import OperatorManager
        OperatorManager(self.main_frame, self)

    def show_backup(self):
        """Show backup & restore screen."""
        self.clear_main_frame()
        from ui.backup_screen import BackupScreen
        BackupScreen(self.main_frame, self)

    def quit_app(self):
        """Exit application"""
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            self.db.close()
            self.destroy()


if __name__ == "__main__":
    app = MainWindow()
    app.mainloop()
