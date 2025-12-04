import os
import struct
import secrets
import threading
from typing import Callable, Optional
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.exceptions import InvalidTag
from .keys import load_public_key, load_private_key


class OperationCancelled(Exception):
    """Raised when an operation was cancelled by the user (via a cancel event)."""
    pass

AES_KEY_SIZE = 32
NONCE_SIZE = 12
CHUNK_SIZE = 64 * 1024
HEADER_MAGIC = b'AFETv1'


def encrypt_file(input_path: str, output_path: str, pubkey_path: str, progress_callback: Optional[Callable[[int, int], None]] = None, cancel_event: Optional[threading.Event] = None) -> None:
    public_key = load_public_key(pubkey_path)

    aes_key = secrets.token_bytes(AES_KEY_SIZE)
    nonce = secrets.token_bytes(NONCE_SIZE)

    encrypted_aes_key = public_key.encrypt(
        aes_key,
        padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
    )

    algorithm = algorithms.AES(aes_key)
    mode = modes.GCM(nonce)
    cipher = Cipher(algorithm, mode)
    encryptor = cipher.encryptor()

    header_bytes = HEADER_MAGIC + struct.pack('>I', len(encrypted_aes_key)) + encrypted_aes_key + nonce
    encryptor.authenticate_additional_data(header_bytes)

    total_size = os.path.getsize(input_path)
    processed = 0
    with open(input_path, 'rb') as fin, open(output_path, 'wb') as fout:
        fout.write(header_bytes)
        while True:
            if cancel_event and cancel_event.is_set():
                # remove partial output
                try:
                    fout.close()
                    os.remove(output_path)
                except Exception:
                    pass
                raise OperationCancelled("Encryption cancelled by user")
            chunk = fin.read(CHUNK_SIZE)
            if not chunk:
                break
            ct = encryptor.update(chunk)
            if ct:
                fout.write(ct)
            processed += len(chunk)
            if progress_callback:
                progress_callback(processed, total_size)
        final_ct = encryptor.finalize()
        if final_ct:
            if cancel_event and cancel_event.is_set():
                try:
                    fout.close()
                    os.remove(output_path)
                except Exception:
                    pass
                raise OperationCancelled("Encryption cancelled by user")
            fout.write(final_ct)
            processed += len(final_ct)
            if progress_callback:
                progress_callback(processed, total_size)
        fout.write(encryptor.tag)


def decrypt_file(input_path: str, output_path: str, privkey_path: str, passphrase: bytes = None, progress_callback: Optional[Callable[[int, int], None]] = None, cancel_event: Optional[threading.Event] = None) -> None:
    private_key = load_private_key(privkey_path, passphrase)

    with open(input_path, 'rb') as fin:
        magic = fin.read(len(HEADER_MAGIC))
        if magic != HEADER_MAGIC:
            raise ValueError("Input file is not a valid AFETv1 encrypted file.")

        header_len_bytes = fin.read(4)
        if len(header_len_bytes) != 4:
            raise ValueError("Corrupt input file: cannot read encrypted key length.")
        (enc_key_len,) = struct.unpack('>I', header_len_bytes)
        encrypted_aes_key = fin.read(enc_key_len)
        if len(encrypted_aes_key) != enc_key_len:
            raise ValueError("Corrupt input file: incomplete encrypted AES key.")

        nonce = fin.read(NONCE_SIZE)
        if len(nonce) != NONCE_SIZE:
            raise ValueError("Corrupt input file: incomplete nonce.")

        file_pos = fin.tell()
        fin.seek(0, os.SEEK_END)
        file_size = fin.tell()
        if file_size < file_pos + 16:
            raise ValueError("Corrupt input file: too small to contain ciphertext and tag.")
        tag_pos = file_size - 16
        fin.seek(tag_pos)
        tag = fin.read(16)
        if len(tag) != 16:
            raise ValueError("Corrupt input file: incomplete tag.")
        fin.seek(file_pos)

    aes_key = private_key.decrypt(
        encrypted_aes_key,
        padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
    )

    algorithm = algorithms.AES(aes_key)
    mode = modes.GCM(nonce, tag)
    cipher = Cipher(algorithm, mode)
    decryptor = cipher.decryptor()
    header_bytes = HEADER_MAGIC + struct.pack('>I', enc_key_len) + encrypted_aes_key + nonce
    decryptor.authenticate_additional_data(header_bytes)

    total = tag_pos - file_pos
    processed = 0
    with open(output_path, 'wb') as fout, open(input_path, 'rb') as fin_stream:
        fin_stream.seek(file_pos)
        remaining = total
        while remaining > 0:
            if cancel_event and cancel_event.is_set():
                try:
                    fout.close()
                    os.remove(output_path)
                except Exception:
                    pass
                raise OperationCancelled("Decryption cancelled by user")
            read_size = CHUNK_SIZE if remaining >= CHUNK_SIZE else remaining
            chunk = fin_stream.read(read_size)
            if not chunk:
                break
            remaining -= len(chunk)
            processed += len(chunk)
            pt = decryptor.update(chunk)
            if pt:
                fout.write(pt)
            if progress_callback:
                progress_callback(processed, total)
        try:
            final = decryptor.finalize()
            if final:
                fout.write(final)
                if progress_callback:
                    # finalize may yield a few bytes
                    progress_callback(processed + len(final), total)
        except InvalidTag:
            try:
                fout.close()
                os.remove(output_path)
            except Exception:
                pass
            raise InvalidTag("Decryption failed: authentication tag mismatch (file may be tampered or wrong key).")
