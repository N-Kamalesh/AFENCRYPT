import os
import struct
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
import secrets

RSA_KEY_SIZE = 4096


def generate_rsa_keypair(priv_path: str, pub_path: str, passphrase: bytes = None) -> None:
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=RSA_KEY_SIZE)
    enc_alg = serialization.BestAvailableEncryption(passphrase) if passphrase else serialization.NoEncryption()

    priv_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=enc_alg,
    )
    with open(priv_path, 'wb') as f:
        f.write(priv_pem)
    try:
        os.chmod(priv_path, 0o600)
    except Exception:
        pass

    pub_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    with open(pub_path, 'wb') as f:
        f.write(pub_pem)


def load_public_key(pub_path: str):
    with open(pub_path, 'rb') as f:
        return serialization.load_pem_public_key(f.read())


def load_private_key(priv_path: str, passphrase: bytes = None):
    with open(priv_path, 'rb') as f:
        return serialization.load_pem_private_key(f.read(), password=passphrase)
