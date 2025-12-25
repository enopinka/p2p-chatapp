import json
import os

# Simpan di dalam folder data
PENDING_FILE = os.path.join("data", "pending_queue.json")

# Pastikan folder data ada
os.makedirs("data", exist_ok=True)


def load_pending_queue():
    if not os.path.exists(PENDING_FILE):
        return []
    try:
        with open(PENDING_FILE, "r") as f:
            return json.load(f)
    except:
        return []


def save_pending_queue(queue_list):
    try:
        with open(PENDING_FILE, "w") as f:
            json.dump(queue_list, f, indent=4)
    except Exception as e:
        print(f"[!] Gagal simpan antrian: {e}")
