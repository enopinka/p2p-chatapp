from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
import os

# DEFINISI PATH
DATA_DIR = "data"
KEYS_DIR = os.path.join(DATA_DIR, "keys")

# Pastikan folder ada saat file ini diimport
os.makedirs(KEYS_DIR, exist_ok=True)


def generate_new_user_keys(name):
    """Generate kunci dan simpan di folder data/keys/"""

    priv_path = os.path.join(KEYS_DIR, f"{name}_private.pem")
    pub_path = os.path.join(KEYS_DIR, f"{name}_public.pem")

    if os.path.exists(priv_path):
        return False

    private_key = rsa.generate_private_key(
        public_exponent=65537, key_size=2048)

    # Simpan Private
    with open(priv_path, "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ))

    # Simpan Public
    public_key = private_key.public_key()
    with open(pub_path, "wb") as f:
        f.write(public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))
    return True
