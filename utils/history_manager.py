import json
import os
import uuid  # <-- Import UUID untuk ID unik
from datetime import datetime

# PATH CONFIG
DATA_DIR = "data"
LOGS_DIR = os.path.join(DATA_DIR, "chat_logs")
os.makedirs(LOGS_DIR, exist_ok=True)


def get_filename(username):
    return os.path.join(LOGS_DIR, f"history_{username}.json")


def load_history(username):
    filename = get_filename(username)
    if not os.path.exists(filename):
        return []
    try:
        with open(filename, "r") as f:
            return json.load(f)
    except:
        return []


def save_message(username, partner, message_content, direction, msg_id=None):
    """Menyimpan pesan dengan ID Unik"""
    history = load_history(username)

    # Kalau msg_id tidak ada (pesan baru), buat ID baru
    if not msg_id:
        msg_id = str(uuid.uuid4())

    new_entry = {
        "id": msg_id,  # <-- ID PENTING
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "sender": username if direction == "out" else partner,
        "receiver": partner if direction == "out" else username,
        "message": message_content,
        "type": direction
    }

    history.append(new_entry)

    with open(get_filename(username), "w") as f:
        json.dump(history, f, indent=4)

    return msg_id  # Kembalikan ID biar UI tau


def delete_message_by_id(username, msg_id):
    """Hapus pesan dari JSON berdasarkan ID"""
    history = load_history(username)

    # Filter: Ambil semua pesan KECUALI yang ID-nya sama dengan msg_id
    new_history = [msg for msg in history if msg.get("id") != msg_id]

    with open(get_filename(username), "w") as f:
        json.dump(new_history, f, indent=4)
