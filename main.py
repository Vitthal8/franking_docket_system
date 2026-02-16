"""
Main Application Entry Point
India Post Franking Docket Management System
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    print("=" * 60)
    print("India Post Franking Docket Management System")
    print("=" * 60)

    try:
        import customtkinter as ctk
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        from ui.login import LoginWindow
        login = LoginWindow()
        login.mainloop()

    except Exception as e:
        print(f"\nError starting application: {e}")
        import traceback; traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
