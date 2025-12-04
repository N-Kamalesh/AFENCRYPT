import sys
import os
import tempfile
# Ensure project root is on sys.path so `afencrypt` can be imported when running tests from the tests/ dir
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from afencrypt.keys import generate_rsa_keypair
from afencrypt.crypto import encrypt_file, decrypt_file


def test_roundtrip(tmp_path):
    priv = str(tmp_path / 'priv.pem')
    pub = str(tmp_path / 'pub.pem')
    generate_rsa_keypair(priv, pub)

    src = str(tmp_path / 'plaintext.txt')
    with open(src, 'wb') as f:
        f.write(b'This is a test message for roundtrip.')

    enc = str(tmp_path / 'plaintext.txt.enc')
    dec = str(tmp_path / 'plaintext_decrypted.txt')

    encrypt_file(src, enc, pub)
    decrypt_file(enc, dec, priv)

    with open(src, 'rb') as f:
        orig = f.read()
    with open(dec, 'rb') as f:
        got = f.read()
    assert orig == got
