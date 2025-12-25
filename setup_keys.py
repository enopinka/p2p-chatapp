# setup_keys.py
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa


def generate_key_pair(name):
    private_key = rsa.generate_private_key(
        public_exponent=65537, key_size=2048)

    # Simpan Private Key (misal: A_private.pem)
    with open(f"{name}_private.pem", "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ))

    # Simpan Public Key (misal: A_public.pem)
    public_key = private_key.public_key()
    with open(f"{name}_public.pem", "wb") as f:
        f.write(public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ))
    print(f"[OK] Kunci untuk {name} berhasil dibuat!")


if __name__ == "__main__":
    generate_key_pair("A")  # User A
    generate_key_pair("B")  # User B
    print("Semua kunci siap!")
