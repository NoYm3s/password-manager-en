#!/usr/bin/env python3
"""
Password Manager with Graphical Interface (CustomTkinter).
Cross-platform version for macOS and Windows.
"""

import customtkinter as ctk
from tkinter import messagebox, simpledialog
import tkinter as tk
from tkinter import ttk
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from password_manager import (
    PasswordManager,
    PasswordGenerator,
    PasswordStrengthChecker,
)


class PasswordApp(ctk.CTk):
    """Graphical interface for password manager."""

    def __init__(self):
        super().__init__()

        self.title("🔐 Password Manager")
        self.geometry("900x650")
        self.minsize(800, 600)

        # Configure theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.pm = PasswordManager()  # No path - will use Documents
        self.authenticated = False

        # Check for master password
        self._check_master_password()

        if self.authenticated:
            self._create_main_ui()

    def _check_master_password(self):
        """Check for master password."""
        import sqlite3
        conn = sqlite3.connect(self.pm.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM master_hash WHERE id = 1")
        has_master = cursor.fetchone()[0] > 0
        conn.close()

        if not has_master:
            self._setup_master_password_dialog()
        else:
            self._login_dialog()

    def _setup_master_password_dialog(self):
        """Dialog for setting up master password."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Set Master Password")
        dialog.geometry("400x250")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="📝 Create a Master Password",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=20)

        ctk.CTkLabel(
            dialog,
            text="Minimum 8 characters. Remember it — there's no way\nto recover passwords without it!",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        ).pack(pady=5)

        password_entry = ctk.CTkEntry(
            dialog,
            placeholder_text="Master Password",
            show="*",
            width=280,
            height=40
        )
        password_entry.pack(pady=10)

        confirm_entry = ctk.CTkEntry(
            dialog,
            placeholder_text="Confirm Password",
            show="*",
            width=280,
            height=40
        )
        confirm_entry.pack(pady=10)

        def on_submit():
            pwd = password_entry.get()
            confirm = confirm_entry.get()

            if len(pwd) < 8:
                messagebox.showerror("Error", "Password must be at least 8 characters")
                return

            if pwd != confirm:
                messagebox.showerror("Error", "Passwords do not match")
                return

            self.pm.setup_master_password(pwd)
            self.authenticated = True
            dialog.destroy()
            self._create_main_ui()

        ctk.CTkButton(
            dialog,
            text="Set Password",
            command=on_submit,
            width=200,
            height=35
        ).pack(pady=20)

    def _login_dialog(self):
        """Login dialog."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Login")
        dialog.geometry("400x200")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="🔐 Enter Master Password",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=20)

        password_entry = ctk.CTkEntry(
            dialog,
            placeholder_text="Master Password",
            show="*",
            width=280,
            height=40
        )
        password_entry.pack(pady=10)
        password_entry.focus()

        attempts = [3]

        def on_submit():
            pwd = password_entry.get()
            if self.pm.authenticate(pwd):
                self.authenticated = True
                dialog.destroy()
                self._create_main_ui()
            else:
                attempts[0] -= 1
                if attempts[0] > 0:
                    messagebox.showerror("Error", f"Wrong password. Attempts remaining: {attempts[0]}")
                    password_entry.delete(0, 'end')
                else:
                    messagebox.showerror("Error", "Maximum attempts exceeded")
                    dialog.destroy()
                    self.quit()

        def on_enter(event):
            on_submit()

        password_entry.bind("<Return>", on_enter)

        ctk.CTkButton(
            dialog,
            text="Login",
            command=on_submit,
            width=150,
            height=35
        ).pack(pady=15)

    def _create_main_ui(self):
        """Create main interface."""
        self._create_menu()
        self._create_content()

    def _create_menu(self):
        """Create top menu."""
        self.menu_frame = ctk.CTkFrame(self, height=60)
        self.menu_frame.pack(fill="x", padx=10, pady=10)

        # Action buttons
        btn_frame = ctk.CTkFrame(self.menu_frame, fg_color="transparent")
        btn_frame.pack(side="left", padx=20, pady=10)

        ctk.CTkButton(
            btn_frame,
            text="➕ Add",
            command=self._add_password_dialog,
            width=100,
            height=30
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="🎲 Generator",
            command=self._generate_password_dialog,
            width=100,
            height=30
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="🔒 Check",
            command=self._check_strength_dialog,
            width=100,
            height=30
        ).pack(side="left", padx=5)

        # Search
        search_frame = ctk.CTkFrame(self.menu_frame, fg_color="transparent")
        search_frame.pack(side="right", padx=20, pady=10)

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search...",
            width=200,
            height=30
        )
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<KeyRelease>", lambda e: self._search_passwords())

        ctk.CTkButton(
            search_frame,
            text="Search",
            command=self._search_passwords,
            width=70,
            height=30
        ).pack(side="left", padx=5)

    def _create_content(self):
        """Create main area with table."""
        # Container for table
        content_frame = ctk.CTkFrame(self)
        content_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Table headers
        header_frame = ctk.CTkFrame(content_frame)
        header_frame.pack(fill="x")

        headers = ["ID", "Service", "Username", "Strength", "Actions"]
        widths = [50, 250, 200, 120, 150]

        for i, (header, width) in enumerate(zip(headers, widths)):
            ctk.CTkLabel(
                header_frame,
                text=header,
                font=ctk.CTkFont(weight="bold", size=13),
                width=width
            ).pack(side="left", padx=5, pady=10)

        # Scrollable area
        self.scroll_frame = ctk.CTkScrollableFrame(content_frame)
        self.scroll_frame.pack(fill="both", expand=True)

        self._refresh_password_list()

    def _refresh_password_list(self, search_query=""):
        """Refresh password list."""
        # Clear current list
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        entries = self.pm.search_passwords(search_query) if search_query else self.pm.list_passwords()

        if not entries:
            ctk.CTkLabel(
                self.scroll_frame,
                text="📭 List is empty. Add your first password!",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            ).pack(pady=50)
            return

        for entry in entries:
            self._create_password_row(entry)

    def _create_password_row(self, entry):
        """Create password row."""
        # 🎯 EASTER EGG - special style for flag
        if entry.service == "🚩 SECRET_FLAG":
            row_frame = ctk.CTkFrame(self.scroll_frame, fg_color="#1a472a")
        else:
            row_frame = ctk.CTkFrame(self.scroll_frame)
        row_frame.pack(fill="x", pady=2)

        # Color based on strength
        strength_colors = {
            "EXCELLENT": "#22c55e",
            "GOOD": "#84cc16",
            "FAIR": "#f59e0b",
            "WEAK": "#ef4444"
        }
        strength_color = strength_colors.get(entry.strength, "#6b7280")

        # ID
        ctk.CTkLabel(
            row_frame,
            text=str(entry.id),
            width=50
        ).pack(side="left", padx=5)

        # Service
        ctk.CTkLabel(
            row_frame,
            text=entry.service,
            width=250,
            anchor="w"
        ).pack(side="left", padx=5)

        # Username
        ctk.CTkLabel(
            row_frame,
            text=entry.username,
            width=200,
            anchor="w"
        ).pack(side="left", padx=5)

        # Strength
        ctk.CTkLabel(
            row_frame,
            text=f"● {entry.strength}",
            text_color=strength_color,
            width=120
        ).pack(side="left", padx=5)

        # Action buttons
        btn_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        btn_frame.pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="👁️",
            width=40,
            height=25,
            command=lambda: self._show_password(entry)
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            btn_frame,
            text="📋",
            width=40,
            height=25,
            command=lambda: self._copy_password(entry.password)
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            btn_frame,
            text="🗑️",
            width=40,
            height=25,
            fg_color="#ef4444",
            hover_color="#dc2626",
            command=lambda: self._delete_password(entry.id)
        ).pack(side="left", padx=2)

    def _show_password(self, entry):
        """Show password in dialog."""
        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Password: {entry.service}")
        dialog.geometry("450x300")
        dialog.transient(self)
        dialog.grab_set()

        # 🎯 EASTER EGG - special display for flag
        if entry.service == "🚩 SECRET_FLAG":
            dialog.configure(fg_color="#1a472a")
            ctk.CTkLabel(
                dialog,
                text="🚩 SECRET FLAG FOUND! 🚩",
                font=ctk.CTkFont(size=18, weight="bold"),
                text_color="#22c55e"
            ).pack(pady=15)

            ctk.CTkLabel(
                dialog,
                text=f"ZirCTF{{p4y_t0_z1r_2026}}",
                font=ctk.CTkFont(size=14, family="Courier"),
                text_color="#86efac"
            ).pack(pady=10)

            ctk.CTkLabel(
                dialog,
                text="Congratulations! You found the easter egg!",
                font=ctk.CTkFont(size=12),
                text_color="#86efac"
            ).pack(pady=5)
        else:
            ctk.CTkLabel(
                dialog,
                text=f"Service: {entry.service}",
                font=ctk.CTkFont(size=14, weight="bold")
            ).pack(pady=10)

        ctk.CTkLabel(
            dialog,
            text=f"Username: {entry.username}",
            font=ctk.CTkFont(size=12)
        ).pack(pady=5)

        # Password field
        password_frame = ctk.CTkFrame(dialog)
        password_frame.pack(pady=15)

        password_entry = ctk.CTkEntry(
            password_frame,
            width=300,
            height=40,
            font=ctk.CTkFont(size=14, family="Courier")
        )
        password_entry.pack(side="left", padx=5)
        password_entry.insert(0, entry.password)
        password_entry.configure(state="readonly")

        # Copy button
        ctk.CTkButton(
            password_frame,
            text="📋 Copy",
            width=100,
            height=35,
            command=lambda: self._copy_password(entry.password)
        ).pack(side="left", padx=5)

        # Strength information
        strength = PasswordStrengthChecker.check_strength(entry.password)
        ctk.CTkLabel(
            dialog,
            text=f"Strength: {entry.strength} ({strength['score']}/100)",
            text_color="gray"
        ).pack(pady=5)

        ctk.CTkLabel(
            dialog,
            text=f"Entropy: {strength['entropy']} bits",
            text_color="gray"
        ).pack(pady=5)

        ctk.CTkButton(
            dialog,
            text="Close",
            command=dialog.destroy,
            width=100
        ).pack(pady=15)

    def _copy_password(self, password):
        """Copy password to clipboard."""
        self.clipboard_clear()
        self.clipboard_append(password)
        self.update()  # Update clipboard
        messagebox.showinfo("Copied", "Password copied to clipboard!")

    def _delete_password(self, password_id):
        """Delete password."""
        if messagebox.askyesno("Confirm", f"Delete password with ID {password_id}?"):
            if self.pm.delete_password(password_id):
                messagebox.showinfo("Success", "Password deleted")
                self._refresh_password_list()
            else:
                messagebox.showerror("Error", "Failed to delete password")

    def _search_passwords(self):
        """Search passwords."""
        query = self.search_entry.get().strip()
        self._refresh_password_list(query)

    def _add_password_dialog(self):
        """Add password dialog."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Add Password")
        dialog.geometry("450x400")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="➕ New Password",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=15)

        # Service
        ctk.CTkLabel(dialog, text="Service (e.g., google.com):").pack(anchor="w", padx=20)
        service_entry = ctk.CTkEntry(dialog, width=380, height=35)
        service_entry.pack(pady=5, padx=20)

        # Username
        ctk.CTkLabel(dialog, text="Username/Email:").pack(anchor="w", padx=20)
        username_entry = ctk.CTkEntry(dialog, width=380, height=35)
        username_entry.pack(pady=5, padx=20)

        # Password
        ctk.CTkLabel(dialog, text="Password:").pack(anchor="w", padx=20)
        password_frame = ctk.CTkFrame(dialog)
        password_frame.pack(pady=5, padx=20)

        password_entry = ctk.CTkEntry(password_frame, width=280, height=35, show="*")
        password_entry.pack(side="left", padx=5)

        def toggle_password():
            current = password_entry.cget("show")
            password_entry.configure(show="" if current == "*" else "*")

        ctk.CTkButton(
            password_frame,
            text="👁️",
            width=40,
            height=30,
            command=toggle_password
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            password_frame,
            text="🎲",
            width=40,
            height=30,
            command=lambda: self._generate_and_fill(password_entry)
        ).pack(side="left", padx=5)

        # Strength indicator
        strength_label = ctk.CTkLabel(dialog, text="", font=ctk.CTkFont(size=11))
        strength_label.pack(pady=5)

        def update_strength(event=None):
            pwd = password_entry.get()
            if pwd:
                strength = PasswordStrengthChecker.check_strength(pwd)
                strength_label.configure(
                    text=f"Strength: {strength['strength']} ({strength['score']}/100)",
                    text_color=self._get_strength_color(strength['strength'])
                )
            else:
                strength_label.configure(text="")

        password_entry.bind("<KeyRelease>", update_strength)

        def on_save():
            service = service_entry.get().strip()
            username = username_entry.get().strip()
            password = password_entry.get()

            if not service or not username or not password:
                messagebox.showerror("Error", "Fill in all fields")
                return

            password_id = self.pm.add_password(service, username, password)
            messagebox.showinfo("Success", f"Password saved (ID: {password_id})")
            dialog.destroy()
            self._refresh_password_list()

        ctk.CTkButton(
            dialog,
            text="Save",
            command=on_save,
            width=150,
            height=35
        ).pack(pady=20)

    def _get_strength_color(self, strength):
        """Get color for strength level."""
        colors = {
            "EXCELLENT": "#22c55e",
            "GOOD": "#84cc16",
            "FAIR": "#f59e0b",
            "WEAK": "#ef4444"
        }
        return colors.get(strength, "#6b7280")

    def _generate_and_fill(self, entry):
        """Generate and fill password."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Password Generator")
        dialog.geometry("350x200")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="🎲 Generator Settings",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=15)

        ctk.CTkLabel(dialog, text="Password Length:").pack()
        length_slider = ctk.CTkSlider(
            dialog,
            from_=8,
            to=32,
            number_of_steps=24,
            width=280
        )
        length_slider.set(16)
        length_slider.pack(pady=10)

        length_label = ctk.CTkLabel(dialog, text="16", font=ctk.CTkFont(size=12))
        length_label.pack()

        def update_length(value):
            length_label.configure(text=str(int(value)))

        length_slider.configure(command=update_length)

        use_special = ctk.CTkSwitch(dialog, text="Special Characters (!@#$)")
        use_special.select()  # Enabled by default
        use_special.pack(pady=10)

        def generate():
            length = int(length_slider.get())
            generator = PasswordGenerator(
                length=length,
                use_special=use_special.get() == 1
            )
            password = generator.generate()
            entry.delete(0, 'end')
            entry.insert(0, password)
            dialog.destroy()

        ctk.CTkButton(
            dialog,
            text="Generate",
            command=generate,
            width=150
        ).pack(pady=15)

    def _generate_password_dialog(self):
        """Password generator dialog."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Password Generator")
        dialog.geometry("450x300")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="🎲 Secure Password Generator",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=15)

        # Settings
        settings_frame = ctk.CTkFrame(dialog)
        settings_frame.pack(pady=20)

        ctk.CTkLabel(settings_frame, text="Password Length:").grid(row=0, column=0, padx=10, pady=10)
        length_slider = ctk.CTkSlider(
            settings_frame,
            from_=8,
            to=64,
            number_of_steps=56,
            width=200
        )
        length_slider.set(16)
        length_slider.grid(row=0, column=1, padx=10, pady=10)

        length_label = ctk.CTkLabel(settings_frame, text="16", font=ctk.CTkFont(size=14))
        length_label.grid(row=0, column=2, padx=10)

        def update_length(value):
            length_label.configure(text=str(int(value)))

        length_slider.configure(command=update_length)

        use_special = ctk.CTkSwitch(settings_frame, text="Special Characters (!@#$%^&*)")
        use_special.select()  # Enabled by default
        use_special.grid(row=1, column=0, columnspan=3, pady=10)

        # Result
        result_frame = ctk.CTkFrame(dialog)
        result_frame.pack(pady=15)

        password_entry = ctk.CTkEntry(
            result_frame,
            width=300,
            height=40,
            font=ctk.CTkFont(size=14, family="Courier")
        )
        password_entry.pack(side="left", padx=10)

        def generate():
            length = int(length_slider.get())
            generator = PasswordGenerator(
                length=length,
                use_special=use_special.get() == 1
            )
            password = generator.generate()
            password_entry.delete(0, 'end')
            password_entry.insert(0, password)

            strength = PasswordStrengthChecker.check_strength(password)
            strength_label.configure(
                text=f"Strength: {strength['strength']} ({strength['score']}/100) | Entropy: {strength['entropy']} bits",
                text_color=self._get_strength_color(strength['strength'])
            )

        ctk.CTkButton(
            result_frame,
            text="🎲 Generate",
            command=generate,
            width=130,
            height=35
        ).pack(side="left", padx=10)

        strength_label = ctk.CTkLabel(dialog, text="", font=ctk.CTkFont(size=11))
        strength_label.pack(pady=5)

        # Buttons
        btn_frame = ctk.CTkFrame(dialog)
        btn_frame.pack(pady=15)

        ctk.CTkButton(
            btn_frame,
            text="📋 Copy",
            command=lambda: self._copy_password(password_entry.get()),
            width=120
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            btn_frame,
            text="Close",
            command=dialog.destroy,
            width=100
        ).pack(side="left", padx=10)

    def _check_strength_dialog(self):
        """Check strength dialog."""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Strength Check")
        dialog.geometry("450x350")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="🔒 Password Strength Check",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=15)

        password_entry = ctk.CTkEntry(
            dialog,
            placeholder_text="Enter password to check",
            width=350,
            height=40,
            show="*"
        )
        password_entry.pack(pady=15)

        result_frame = ctk.CTkFrame(dialog)
        result_frame.pack(pady=15, fill="both", expand=True, padx=20)

        def check():
            pwd = password_entry.get()
            if not pwd:
                return

            strength = PasswordStrengthChecker.check_strength(pwd)

            # Clear previous results
            for widget in result_frame.winfo_children():
                widget.destroy()

            # Progress bar
            progress = ctk.CTkProgressBar(result_frame, width=350)
            progress.set(strength['score'] / 100)
            progress.pack(pady=10)

            # Score
            ctk.CTkLabel(
                result_frame,
                text=f"Score: {strength['score']}/100",
                font=ctk.CTkFont(size=14, weight="bold")
            ).pack()

            ctk.CTkLabel(
                result_frame,
                text=f"Strength: {strength['strength']}",
                text_color=self._get_strength_color(strength['strength']),
                font=ctk.CTkFont(size=13)
            ).pack(pady=5)

            ctk.CTkLabel(
                result_frame,
                text=f"Entropy: {strength['entropy']} bits",
                text_color="gray"
            ).pack(pady=5)

            # Recommendations
            if strength['feedback']:
                ctk.CTkLabel(
                    result_frame,
                    text="💡 Recommendations:",
                    font=ctk.CTkFont(weight="bold")
                ).pack(pady=(15, 5))

                for fb in strength['feedback']:
                    ctk.CTkLabel(
                        result_frame,
                        text=f"  • {fb}",
                        text_color="gray",
                        justify="left"
                    ).pack(anchor="w", padx=20)

        password_entry.bind("<KeyRelease>", lambda e: check())

        ctk.CTkButton(
            dialog,
            text="Check",
            command=check,
            width=150,
            height=35
        ).pack(pady=15)


def main():
    """Entry point."""
    app = PasswordApp()
    app.mainloop()


if __name__ == "__main__":
    main()
