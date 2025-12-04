# Hybrid AES-GCM & RSA-OAEP Encryptor

AESEncryptor-RSAWrap (package: `afencrypt`) is a compact Python tool that implements a hybrid file encryption scheme:

- AES-GCM (AES-256) for fast, authenticated bulk encryption
- RSA-OAEP (RSA-4096 by default) to wrap the AES key for easy public-key distribution

This repository contains:

- `afencrypt/keys.py` — RSA key generation and key loading helpers
- `afencrypt/crypto.py` — streaming encrypt/decrypt functions (AES-GCM + RSA-OAEP hybrid)
- `afencrypt/cli.py` — command-line interface for genkeys / encrypt / decrypt / gui
- `afencrypt/gui.py` — simple Tkinter GUI frontend with progress and cancel support
- `run_gui.py`, `advanced_file_encryptor.py` — small entrypoint scripts
- `build_gui.py` and `afencrypt_gui.spec` — PyInstaller helper and spec for packaging a single-file GUI executable

Table of contents

- Features
- Installation
- Quick start (CLI)
- GUI usage
- File format
- Security notes
- Testing
- Building a GUI executable
- Contributing
- License

---

## Features

- Hybrid encryption: AES-GCM (symmetric) + RSA-OAEP (asymmetric key wrap)
- Streaming encryption/decryption with bounded memory (64 KiB chunks)
- Progress callbacks and GUI with cancel support
- Simple CLI and GUI frontends
- Tamper detection via GCM authentication tag

## Installation

Recommended: create a virtual environment and install dependencies:

```bash
python -m venv .venv
# On Git Bash / bash.exe on Windows:
source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

The only required runtime dependency is `cryptography` (version >= 3.4). `pyinstaller` is only needed for building the GUI executable.

To install the package locally (optional):

```bash
python -m pip install .
# then use the console script `afencrypt` (if desired)
```

## Quick start (CLI)

Generate an RSA keypair:

```bash
python advanced_file_encryptor.py genkeys --priv private.pem --pub public.pem
```

Encrypt a file using a recipient's public key:

```bash
python advanced_file_encryptor.py encrypt --pub public.pem --in secret.txt --out secret.txt.enc
```

Decrypt using your private key:

```bash
python advanced_file_encryptor.py decrypt --priv private.pem --in secret.txt.enc --out secret_decrypted.txt
```

Notes:

- The CLI wrapper lives in `afencrypt/cli.py` and exposes the same functions used by the GUI.

## GUI usage

Start the Tkinter GUI:

```bash
python run_gui.py
```

The GUI supports:

- Generating a keypair (save private/public PEM files)
- Selecting a public key, input file, and saving an encrypted `.enc` output
- Selecting a private key and encrypted file to decrypt to plaintext
- Progress bar, elapsed time, ETA, and ability to cancel long operations

Suggested screenshots for documentation: put them in `docs/images/` and reference from `docs/Documentation.md`.

## File format

Encrypted files follow a compact authenticated layout used by the implementation:

- `HEADER_MAGIC` (6 bytes): ASCII `AFETv1`
- 4-byte big-endian unsigned integer: length L of RSA-wrapped AES key
- `encrypted_aes_key` (L bytes): RSA-OAEP ciphertext
- `nonce` (12 bytes): AES-GCM nonce
- `ciphertext` (variable): AES-GCM ciphertext of the plaintext
- `tag` (16 bytes): AES-GCM authentication tag appended at the end of the file

The header (magic + wrapped key length + wrapped key + nonce) is authenticated as AAD (Associated Authenticated Data) so header tampering is detected.

## Security notes

- AES key size: 256 bits (AES-256)
- GCM nonce: 12 bytes (fresh nonce per file)
- RSA key size: 4096 bits by default (can be changed in `afencrypt/keys.py`)
- Random values are generated with `secrets.token_bytes` (CSPRNG)

Recommendations:

- Keep private keys secure (restrict filesystem permissions or use OS keystores)
- Do not reuse keys/nonces for multiple encryptions with the same AES key
- If using passphrases, derive keys with a strong KDF (PBKDF2/scrypt/Argon2) — the demo supports an optional passphrase but does not perform an expensive KDF by default
- For production, consider hardware-backed key storage (HSM, TPM) or platform keystores

## Testing

Run the test suite (pytest is recommended):

```bash
python -m pip install pytest
pytest -q
```

Unit tests include `tests/test_roundtrip.py` (round-trip encrypt/decrypt) and `tests/test_tamper.py` (tamper detection).

## Building a GUI executable (Windows)

This repository includes a small helper `build_gui.py` that runs PyInstaller to build a single-file GUI executable.

1. Ensure `pyinstaller` is installed in your environment (it's listed in `requirements.txt`).
2. Run the helper:

```bash
python build_gui.py
```

Built executable will be placed in `dist/afencrypt_gui.exe` by default.

If you need console output for debugging, remove `--noconsole` from the PyInstaller command in `build_gui.py`.

## Contributing

Contributions are welcome. Suggested small improvements:

- Add GUI features (drag & drop, persistent last-used paths, icons)
- Add a stronger passphrase workflow with a proper KDF
- Add installer scripts (NSIS) for Windows distribution
- Add packaging metadata for PyPI if you want a published package name

Please run tests locally before submitting pull requests and keep changes small and focused.

## License

This repository does not contain an explicit license file. If you plan to publish the project publicly, add a license (for example, `MIT`, `Apache-2.0`, or another permissive license) to clarify reuse terms.

---

If you'd like, I can:

- Add badges (build, license) to the top of this README
- Generate a short `CONTRIBUTING.md` and `CHANGELOG.md`
- Create a packaged release with a custom icon and embedded version info
