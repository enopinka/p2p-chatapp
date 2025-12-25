import socket
import threading
import time
from utils.crypto_manager import CryptoManager
from utils.pending_manager import load_pending_queue, save_pending_queue


class P2PClient:
    def __init__(self, my_port, ui_callback, private_key_file):
        self.my_port = my_port
        self.ui_callback = ui_callback
        self.crypto_helper = CryptoManager(private_key_file, None)

        self.running = False
        self.sock = None

        self.lock = threading.Lock()
        self.pending_messages = load_pending_queue()

        for item in self.pending_messages:
            if 'next_try' not in item:
                item['next_try'] = time.time()

        if self.pending_messages:
            print(f"[*] Loaded {len(self.pending_messages)} pending messages.")

        threading.Thread(target=self._retry_worker, daemon=True).start()

    def start_server(self):
        self.running = True
        threading.Thread(target=self._listen_loop, daemon=True).start()

    def stop_server(self):
        self.running = False
        if self.sock:
            try:
                self.sock.close()
            except:
                pass

    def _listen_loop(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.sock.bind(('0.0.0.0', self.my_port))
            self.sock.listen()
            while self.running:
                try:
                    conn, addr = self.sock.accept()
                    threading.Thread(target=self._handle_conn,
                                     args=(conn,), daemon=True).start()
                except:
                    break
        except Exception as e:
            print(f"Server Bind Error: {e}")
        finally:
            self.sock.close()

    def _handle_conn(self, conn):
        try:
            data = conn.recv(4096)
            if data:
                msg = self.crypto_helper.decrypt(data)
                self.ui_callback(f"Pesan Masuk: {msg}")
        except:
            pass
        finally:
            conn.close()

    # SEND MESSAGE
    def send_message(self, target_ip, target_port, message, partner_key_file):
        # 1. Coba kirim langsung
        success = self._try_send_socket(
            target_ip, target_port, message, partner_key_file)

        # 2. Jika Gagal, Masukkan Antrian
        if not success:
            with self.lock:
                # Cek Duplikat
                is_duplicate = False
                for item in self.pending_messages:
                    if (item['ip'] == target_ip and
                        item['port'] == target_port and
                            item['msg'] == message):
                        is_duplicate = True
                        break

                if not is_duplicate:
                    self.pending_messages.append({
                        'ip': target_ip,
                        'port': target_port,
                        'msg': message,
                        'key': partner_key_file,
                        'attempts': 0,
                        'next_try': time.time() + 2  # Coba lagi 2 detik dari sekarang
                    })
                    save_pending_queue(self.pending_messages)

            return True

        return True

    def _try_send_socket(self, ip, port, msg, key_file):
        try:
            temp_crypto = CryptoManager(None, key_file)
            encrypted = temp_crypto.encrypt(msg)

            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1.0)
            s.connect((ip, port))
            s.send(encrypted)
            s.close()
            return True
        except:
            return False

    # SMART WORKER (BACKOFF & SILENT)
    def _retry_worker(self):
        while True:
            time.sleep(1)

            with self.lock:
                if not self.pending_messages:
                    continue

                now = time.time()
                active_queue = self.pending_messages[:]
                self.pending_messages.clear()

            still_failed = []
            queue_changed = False

            for item in active_queue:
                if now >= item['next_try']:

                    # Coba kirim diam-diam
                    success = self._try_send_socket(
                        item['ip'], item['port'], item['msg'], item['key'])

                    if success:
                        print(
                            f" [Auto-Resend] Pesan ke {item['port']} BERHASIL!")
                        queue_changed = True
                    else:
                        # Gagal lagi? Mundurkan waktu coba berikutnya (Backoff)
                        item['attempts'] += 1
                        wait_time = min(item['attempts'] * 5, 60)
                        item['next_try'] = now + wait_time

                        # Masukkan lagi ke list gagal
                        if item['attempts'] < 100:
                            still_failed.append(item)
                        else:
                            queue_changed = True
                else:
                    still_failed.append(item)

            # Kembalikan ke memori utama
            with self.lock:
                new_incoming = self.pending_messages[:]
                self.pending_messages = still_failed + new_incoming

                if queue_changed:
                    save_pending_queue(self.pending_messages)
