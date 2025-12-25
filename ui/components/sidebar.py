import customtkinter as ctk
from ui.styles import *


class Sidebar(ctk.CTkFrame):
    def __init__(self, parent, logout_callback, contact_callback):
        super().__init__(parent, width=260, corner_radius=0, fg_color=BG_SIDE)
        self.logout_callback = logout_callback
        self.contact_callback = contact_callback
        self.grid_rowconfigure(1, weight=1)

        # Header
        self.profile_frame = ctk.CTkFrame(
            self, height=80, corner_radius=0, fg_color="transparent")
        self.profile_frame.grid(row=0, column=0, sticky="ew")

        self.lbl_app_name = ctk.CTkLabel(self.profile_frame, text="VioletLink", font=(
            "Futura", 20, "bold"), text_color=ACCENT)
        self.lbl_app_name.pack(side="left", padx=20, pady=25)

        self.btn_logout = ctk.CTkButton(
            self.profile_frame, text="Logout", width=60, height=25,
            fg_color="#330000", hover_color=DANGER, font=("Arial", 10),
            command=self.logout_callback
        )
        self.btn_logout.pack(side="right", padx=15)

        # Contact List
        self.contact_list = ctk.CTkScrollableFrame(
            self, fg_color="transparent")
        self.contact_list.grid(row=1, column=0, sticky="nsew", pady=10)

    def update_profile_name(self, name):
        self.lbl_app_name.configure(text=f"Hi, {name}")

    def refresh_contacts(self, contacts, current_user, active_partner):
        # Bersihkan list lama
        for widget in self.contact_list.winfo_children():
            widget.destroy()

        for name in contacts:
            if name == current_user:
                continue

            btn_color = BG_SIDE
            if active_partner == name:
                btn_color = "#1f1f1f"

            btn = ctk.CTkButton(
                self.contact_list,
                text=f"{name}",
                font=("Arial", 14),
                anchor="w",
                height=55,
                fg_color=btn_color,
                hover_color="#1f1f1f",
                corner_radius=10,
                command=lambda u=name: self.contact_callback(u)
            )
            btn.pack(fill="x", pady=2, padx=10)
