import customtkinter as ctk
from ui.styles import *
from ui.dialogs.add_user import AddUserDialog


class LoginDialog(ctk.CTkToplevel):
    def __init__(self, parent, contacts, on_login_success):
        super().__init__(parent)
        self.contacts = contacts
        self.callback = on_login_success
        self.parent_app = parent

        self.title("Chatify Login")
        self.geometry("320x480")
        self.configure(fg_color=BG_MAIN)
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        ctk.CTkLabel(self, text="Chatify", font=(
            "Futura", 28, "bold"), text_color=ACCENT).pack(pady=(50, 5))
        ctk.CTkLabel(self, text="Secure P2P Messenger", font=(
            "Arial", 12), text_color=TEXT_GREY).pack(pady=(0, 20))

        self.scroll_frame = ctk.CTkScrollableFrame(
            self, width=240, height=200, corner_radius=15, fg_color=BG_SIDE)
        self.scroll_frame.pack(pady=10)

        if not contacts:
            ctk.CTkLabel(self.scroll_frame, text="No users found.",
                         text_color=TEXT_GREY).pack(pady=30)

        for name in contacts:
            ctk.CTkButton(
                self.scroll_frame, text=f"{name}", font=("Arial", 14, "bold"),
                fg_color="transparent", border_width=1, border_color=ACCENT,
                text_color=TEXT_WHITE, hover_color=ACCENT, height=40,
                command=lambda u=name: self.confirm_login(u)
            ).pack(fill="x", pady=4, padx=5)

        ctk.CTkButton(self, text="+ Create New", fg_color="transparent", border_width=1, border_color=TEXT_GREY,
                      text_color=TEXT_GREY, command=self.open_register, width=150).pack(pady=20, side="bottom")

    def confirm_login(self, username):
        self.callback(username)
        self.destroy()

    def open_register(self):
        AddUserDialog(self, self.handle_register)

    def handle_register(self, name, port):
        return self.parent_app.add_new_user_logic(name, port)

    def on_close(self):
        self.parent_app.destroy()
