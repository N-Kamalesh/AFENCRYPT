import sys
import os
import tempfile
import struct
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from afencrypt.keys import generate_rsa_keypair
from afencrypt.crypto import encrypt_file, decrypt_file
from cryptography.exceptions import InvalidTag


def test_tamper_detect(tmp_path):
    priv = str(tmp_path / 'priv.pem')
    pub = str(tmp_path / 'pub.pem')
    generate_rsa_keypair(priv, pub)

    src = str(tmp_path / 'plaintext.txt')
    with open(src, 'wb') as f:
        f.write(b'This is a test message for tamper detection.')

    enc = str(tmp_path / 'plaintext.txt.enc')
    dec = str(tmp_path / 'plaintext_decrypted.txt')

    encrypt_file(src, enc, pub)

    # Tamper: flip a byte in the ciphertext (skip header and wrapped key)
    with open(enc, 'r+b') as f:
        # read header magic
        f.seek(0)
        magic = f.read(6)
        assert magic == b'AFETv1'
        # read enc key len
        key_len_bytes = f.read(4)
        (klen,) = struct.unpack('>I', key_len_bytes)
        # skip encrypted key and nonce
        f.seek(4 + klen + 12, os.SEEK_CUR)
        # now at start of ciphertext; flip one byte if exists
        pos = f.tell()
        b = f.read(1)
        if b:
            f.seek(pos)
            f.write(bytes([b[0] ^ 0xFF]))

    # Decryption should raise InvalidTag
    try:
        decrypt_file(enc, dec, priv)
        assert False, 'Decryption should have failed due to tampering'
    except InvalidTag:
        pass
