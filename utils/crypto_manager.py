import sys
import os
import base64  # <--- INI YANG TADI KURANG
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding


class CryptoManager:
    def __init__(self, private_key_file, public_key_file):
        self.private_key = self._load_private(private_key_file)
        self.partner_key = self._load_public(public_key_file)

    def _load_private(self, filepath):
        """Fungsi internal untuk memuat kunci privat"""
        if not filepath:
            return None

        try:
            with open(filepath, "rb") as f:
                return serialization.load_pem_private_key(f.read(), password=None)
        except FileNotFoundError:
            print(f"[!] Error: Private Key '{filepath}' tidak ditemukan.")
            return None
        except Exception as e:
            print(f"[!] Error load private key: {e}")
            return None

    def _load_public(self, filepath):
        """Fungsi internal untuk memuat kunci publik"""
        if not filepath:
            return None

        try:
            with open(filepath, "rb") as f:
                return serialization.load_pem_public_key(f.read())
        except FileNotFoundError:
            print(f"[!] Error: Public Key '{filepath}' tidak ditemukan.")
            return None
        except Exception as e:
            print(f"[!] Error load public key: {e}")
            return None

    def encrypt(self, message):
        """Enkripsi untuk dikirim ke jaringan (Output: Bytes)"""
        if not self.partner_key:
            raise Exception("Public Key partner belum dimuat!")

        return self.partner_key.encrypt(
            message.encode('utf-8'),
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                         algorithm=hashes.SHA256(), label=None)
        )

    def decrypt(self, ciphertext):
        """Dekripsi pesan dari jaringan"""
        if not self.private_key:
            raise Exception("Private Key sendiri belum dimuat!")

        decrypted = self.private_key.decrypt(
            ciphertext,
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                         algorithm=hashes.SHA256(), label=None)
        )
        return decrypted.decode('utf-8')

    # --- FITUR PENYIMPANAN DATA (LOCAL STORAGE) ---

    def encrypt_for_storage(self, message):
        """Enkripsi pesan pakai Public Key SENDIRI (agar aman di JSON)"""
        if not self.private_key:
            return message

        # Ambil Public Key diri sendiri dari Private Key
        my_public_key = self.private_key.public_key()

        encrypted = my_public_key.encrypt(
            message.encode('utf-8'),
            padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                         algorithm=hashes.SHA256(), label=None)
        )
        # Ubah bytes aneh jadi teks Base64 biar bisa masuk JSON
        return base64.b64encode(encrypted).decode('utf-8')

    def decrypt_from_storage(self, b64_message):
        """Dekripsi pesan dari JSON pakai Private Key SENDIRI"""
        if not self.private_key:
            return b64_message

        try:
            # Ubah balik dari Base64 ke Bytes
            encrypted_bytes = base64.b64decode(b64_message)

            decrypted = self.private_key.decrypt(
                encrypted_bytes,
                padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                             algorithm=hashes.SHA256(), label=None)
            )
            return decrypted.decode('utf-8')
        except Exception as e:
            return f"[Error Decrypt: {e}]"
