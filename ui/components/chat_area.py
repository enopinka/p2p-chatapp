import customtkinter as ctk
from datetime import datetime
from ui.styles import *


class ChatArea(ctk.CTkFrame):
    # Perhatikan: hanya ada 'on_send_callback', TIDAK ADA 'on_delete_callback'
    def __init__(self, parent, on_send_callback):
        super().__init__(parent, corner_radius=0, fg_color=BG_MAIN)
        self.on_send_callback = on_send_callback

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # 1. Header (Nama Partner)
        self.header = ctk.CTkFrame(
            self, height=60, corner_radius=0, fg_color=BG_MAIN)
        self.header.grid(row=0, column=0, sticky="ew")

        # Garis pemisah bawah header
        ctk.CTkFrame(self.header, height=1, fg_color="#222").pack(
            side="bottom", fill="x")

        self.lbl_partner = ctk.CTkLabel(self.header, text="", font=(
            "Futura", 18, "bold"), text_color="white")
        self.lbl_partner.pack(side="left", padx=30, pady=15)

        # 2. Area Chat Bubbles (Scrollable)
        self.bubbles = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.bubbles.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        # 3. Input Area (Bawah)
        self.input_area = ctk.CTkFrame(
            self, height=80, corner_radius=0, fg_color=BG_MAIN)
        self.input_area.grid(row=2, column=0, sticky="ew")
        self.input_area.grid_columnconfigure(0, weight=1)

        self.entry_msg = ctk.CTkEntry(
            self.input_area, placeholder_text="Type a message...", height=50, corner_radius=25,
            fg_color=BG_SIDE, border_color="#333", text_color="white"
        )
        self.entry_msg.grid(row=0, column=0, padx=20, pady=15, sticky="ew")
        # Bind tombol Enter buat kirim
        self.entry_msg.bind("<Return>", self.trigger_send)

        self.btn_send = ctk.CTkButton(
            self.input_area, text="➤", width=50, height=50, corner_radius=25,
            fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color="white",
            command=self.trigger_send
        )
        self.btn_send.grid(row=0, column=1, padx=(0, 20))

    def set_partner_name(self, name):
        self.lbl_partner.configure(text=name)

    def clear_bubbles(self):
        for widget in self.bubbles.winfo_children():
            widget.destroy()

    def trigger_send(self, event=None):
        msg = self.entry_msg.get()
        if msg:
            self.on_send_callback(msg)
            self.entry_msg.delete(0, "end")

    def add_bubble(self, message, is_sender, sender_name=""):
        color = BUBBLE_ME if is_sender else BUBBLE_YOU
        align = "e" if is_sender else "w"

        container = ctk.CTkFrame(self.bubbles, fg_color="transparent")
        container.pack(fill="x", pady=5, padx=10, anchor=align)

        msg_frame = ctk.CTkFrame(container, fg_color=color, corner_radius=15)
        msg_frame.pack(anchor=align)

        label = ctk.CTkLabel(msg_frame, text=message, font=(
            "Arial", 14), text_color="white", wraplength=400, justify="left")
        label.pack(padx=15, pady=(10, 5))

        time_str = datetime.now().strftime("%H:%M")
        ctk.CTkLabel(msg_frame, text=time_str, font=("Arial", 9),
                     text_color="gray").pack(anchor="e", padx=10, pady=(0, 5))

        # Auto scroll ke bawah
        self.bubbles._parent_canvas.yview_moveto(1.0)
