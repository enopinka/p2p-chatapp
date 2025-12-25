import customtkinter as ctk
from tkinter import messagebox
import json
import os
from core.client import P2PClient
from utils.key_gen import generate_new_user_keys
from utils.history_manager import save_message, load_history
from ui.styles import *  # ambil style dari sini biar ga ribet

# import komponen ui
from ui.dialogs.login import LoginDialog
from ui.components.sidebar import Sidebar
from ui.components.chat_area import ChatArea

# config path
DATA_DIR = "data"
KEYS_DIR = os.path.join(DATA_DIR, "keys")
CONTACTS_FILE = os.path.join(DATA_DIR, "contacts.json")
os.makedirs(KEYS_DIR, exist_ok=True)


class ChatWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        # settingan window
        ctk.set_appearance_mode(THEME_MODE)
        self.title("TerraChat P2P")
        self.geometry("1000x700")
        self.configure(fg_color=BG_MAIN)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.contacts = self.load_contacts()
        self.client_logic = None
        self.current_user = None
        self.active_partner = None

        # pasang komponen sidebar sama chat area
        self.sidebar = Sidebar(
            self, logout_callback=self.perform_logout, contact_callback=self.select_partner)
        self.chat_area = ChatArea(self, on_send_callback=self.handle_send)

        # umpetin dulu main window, munculin login dialog
        self.withdraw()
        self.after(100, self.show_login)

    # --- Login System ---

    def show_login(self):
        self.contacts = self.load_contacts()
        LoginDialog(self, self.contacts, self.on_login_success)

    def on_login_success(self, username):
        self.current_user = username
        data = self.contacts[username]
        priv_key = os.path.join(KEYS_DIR, f"{username}_private.pem")

        # cek key file ada atau ngga
        if not os.path.exists(priv_key):
            messagebox.showerror(
                "Error", "Key file hilang! Silakan buat user baru.")
            self.destroy()
            return

        # nyalain client core buat listen port
        self.client_logic = P2PClient(
            data['port'], self.on_incoming_message, priv_key)
        self.client_logic.start_server()

        # tampilin ui utama
        self.deiconify()
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.chat_area.grid(row=0, column=1, sticky="nsew")

        self.sidebar.update_profile_name(username)
        self.sidebar.refresh_contacts(
            self.contacts, self.current_user, self.active_partner)

    def perform_logout(self):
        if messagebox.askyesno("Logout", "Yakin ingin keluar?"):
            if self.client_logic:
                self.client_logic.stop_server()
                self.client_logic = None

            # reset state
            self.active_partner = None
            self.current_user = None
            self.chat_area.set_partner_name("")
            self.chat_area.clear_bubbles()

            # balik ke login
            self.withdraw()
            self.show_login()

    # --- Chat Logic ---

    def select_partner(self, name):
        self.active_partner = name
        self.sidebar.refresh_contacts(
            self.contacts, self.current_user, self.active_partner)
        self.chat_area.set_partner_name(name)
        self.load_history_to_ui(name)

    def load_history_to_ui(self, partner):
        self.chat_area.clear_bubbles()
        history = load_history(self.current_user)

        for chat in history:
            # filter chat sesuai partner yang dipilih
            if (chat['sender'] == self.current_user and chat['receiver'] == partner) or \
               (chat['sender'] == partner and chat['receiver'] == self.current_user):

                content = chat['message']
                # decrypt kalo bisa
                try:
                    content = self.client_logic.crypto_helper.decrypt_from_storage(
                        content)
                except:
                    pass

                is_me = (chat['sender'] == self.current_user)
                self.chat_area.add_bubble(content, is_me, chat['sender'])

    def handle_send(self, raw_msg):
        if not self.active_partner:
            return

        # bungkus pesan: PENGIRIM|PESAN
        payload = f"{self.current_user}|{raw_msg}"
        data = self.contacts[self.active_partner]
        target_key = os.path.join(KEYS_DIR, data['public_key'])

        success = self.client_logic.send_message(
            data['ip'], data['port'], payload, target_key)

        # update ui kalo sukses atau masuk queue
        if success:
            self.chat_area.add_bubble(raw_msg, True)
            try:
                # simpan ke history lokal (dienkripsi)
                enc = self.client_logic.crypto_helper.encrypt_for_storage(
                    raw_msg)
                save_message(self.current_user,
                             self.active_partner, enc, "out")
            except:
                pass

    # --- Incoming Handler ---

    def on_incoming_message(self, message):
        # callback dari socket client
        try:
            clean = message.replace("Pesan Masuk: ", "")

            if "|" in clean:
                sender, content = clean.split("|", 1)
            else:
                sender, content = "Unknown", clean

            # simpan pesan masuk
            try:
                enc = self.client_logic.crypto_helper.encrypt_for_storage(
                    content)
                save_message(self.current_user, sender, enc, "in")
            except:
                pass

            # kalo lagi chat sama orangnya, langsung munculin
            if self.active_partner == sender:
                self.chat_area.add_bubble(content, False, sender)

        except Exception as e:
            print(f"Error processing incoming message: {e}")

    # --- Utils ---

    def load_contacts(self):
        if not os.path.exists(CONTACTS_FILE):
            return {}
        try:
            with open(CONTACTS_FILE, "r") as f:
                return json.load(f)
        except:
            return {}

    def add_new_user_logic(self, name, port):
        if name in self.contacts:
            messagebox.showerror("Error", "Username sudah ada!")
            return False

        try:
            generate_new_user_keys(name)
        except Exception as e:
            messagebox.showerror("Error", f"Gagal generate key: {e}")
            return False

        # simpan kontak baru (localhost dulu buat demo)
        self.contacts[name] = {
            "ip": "127.0.0.1",
            "port": port,
            "public_key": f"{name}_public.pem"
        }

        with open(CONTACTS_FILE, "w") as f:
            json.dump(self.contacts, f, indent=4)

        return True
