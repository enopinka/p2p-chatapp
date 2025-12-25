import customtkinter as ctk
from tkinter import messagebox
from ui.styles import *


class AddUserDialog(ctk.CTkToplevel):
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.callback = callback
        self.title("New Identity")
        self.geometry("300x280")
        self.configure(fg_color=BG_MAIN)
        self.attributes("-topmost", True)
        self.resizable(False, False)

        ctk.CTkLabel(self, text="Create Identity", font=(
            "Futura", 18, "bold"), text_color=ACCENT).pack(pady=(25, 10))

        self.entry_name = ctk.CTkEntry(
            self, placeholder_text="Username", fg_color=BG_SIDE, border_color=ACCENT)
        self.entry_name.pack(pady=5)

        self.entry_port = ctk.CTkEntry(
            self, placeholder_text="Port (e.g. 3333)", fg_color=BG_SIDE, border_color=ACCENT)
        self.entry_port.pack(pady=5)

        ctk.CTkButton(self, text="Generate Keys", command=self.on_save,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER, corner_radius=20).pack(pady=20)

    def on_save(self):
        name = self.entry_name.get()
        port = self.entry_port.get()
        if not name or not port:
            return
        try:
            success = self.callback(name, int(port))
            if success:
                self.destroy()
        except ValueError:
            messagebox.showerror("Error", "Port must be number")
