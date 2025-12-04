## Abstract

The Hybrid AES-GCM & RSA-OAEP Encryptor (afencrypt) provides a compact, well-structured Python package for hybrid file encryption using RSA-OAEP for key wrapping and AES-GCM for file payload encryption. This documentation explains the project's goals, architecture, tools used, sample I/P and O/P, implementation details (software and hardware), and how to execute the software (both CLI and GUI). It also lists references used during development.

## Introduction

This project implements a hybrid cryptosystem that combines asymmetric and symmetric cryptography to encrypt files securely and conveniently. The asymmetric (RSA) keys are used to encrypt (wrap) a symmetric AES-GCM key which is then used to encrypt the file content. The repository includes:

- A reusable library in the `afencrypt` package
- A simple CLI wrapper for scripting and command-line use
- A GUI frontend that can be launched with `run_gui.py`
- Example/demo files in the `demo/` folder

Primary use cases:

- Securely encrypt and decrypt files for storage or transfer
- Generate keypairs for asymmetric encryption
- Demonstrate round-trip encryption/decryption with test files

## Architecture

High-level module responsibilities:

- `afencrypt/keys.py` — helpers for RSA key generation, loading, and saving
- `afencrypt/crypto.py` — core hybrid encryption and decryption (AES-GCM payload + RSA-OAEP key wrapping)
- `afencrypt/cli.py` — command-line interface (genkeys, encrypt, decrypt wrappers)
- `afencrypt/gui.py` — GUI entrypoint and UI logic (invoked from `run_gui.py`)
- `run_gui.py` — top-level script that calls `afencrypt.gui.gui_main()` to start the GUI

Data flow (simplified):

1. User requests encryption via CLI or GUI.
2. Library generates a new symmetric key (AES-GCM) for the file.
3. Symmetric key encrypts the file content; RSA public key encrypts (wraps) the symmetric key.
4. Encrypted file contains wrapped key + AES-GCM ciphertext and tag.
5. For decryption, RSA private key unwraps the AES key, then AES-GCM decrypts the payload.

## Tools used

- Python 3.8+ (developed and tested with modern Python 3.x)
- cryptography (library) — provides RSA and AES-GCM primitives (README specifies `cryptography>=3.4`)
- pip / virtualenv — for dependency management
- (Optional) PyInstaller — a build directory exists in the repo indicating a packaged GUI binary may have been produced during development

Additional tooling and helper scripts present in the repository:

- `advanced_file_encryptor.py` — compatibility wrapper that preserves the original top-level entrypoint by invoking the CLI (`afencrypt.cli.main()`).
- `run_gui.py` — small launcher that calls `afencrypt.gui.gui_main()` to start the Tkinter GUI.
- `build_gui.py` and `afencrypt_gui.spec` — helper and spec used to create a PyInstaller-built GUI executable (`afencrypt_gui`).

Files that indicate tool usage:

- `requirements.txt` — lists runtime dependencies
- `pyproject.toml` — project metadata and console script entrypoint for `afencrypt` CLI

## I/P and O/P screenshot (guidance)

Use the demo files in the `demo/` directory to produce input/output screenshots for the report. Suggested items to capture:

- Input (I/P): `demo/test_small.txt` opened in a text editor, or the GUI screen with that file selected.
- Output (O/P): `demo/encrypted_file.enc` shown in a file explorer and `demo/decrypted_file.txt` opened to show correct contents.
- Keys: `demo/public_demo.pem` and `demo/priv_demo.pem` as separate screenshots to confirm key presence.

Suggested workflow to create screenshots and include them in the documentation:

1. Run the GUI or CLI to encrypt `demo/test_small.txt` and produce `demo/encrypted_file.enc`.
2. Decrypt back to `demo/decrypted_file.txt` to show round-trip success.
3. Capture screenshots (Windows Snipping Tool, or `PrtSc`), and save them to `docs/images/` with descriptive names (e.g. `docs/images/ip_test_small.png`, `docs/images/op_encrypted_file.png`).
4. In this `docs/Documentation.md` file or a final report, embed the images or provide file paths and captions. (Placeholders are used in this repo; replace with actual image files after capturing.)

Notes: keep sensitive material out of shared screenshots (do not include private keys in images if you plan to publish the report publicly).

Example screenshot filenames (suggested):

- `docs/images/ip_test_small.png` — the input text file opened in an editor or selected in the GUI.
- `docs/images/op_encrypted_file.png` — the encrypted `.enc` file visible in Explorer and the GUI success message.
- `docs/images/op_decrypted_file.png` — the decrypted plaintext opened to show original contents.

Tip: put images under `docs/images/` and reference them from this Markdown using relative paths.

## Implementation steps (Software and Hardware used)

Software

- OS: Windows (developer workspace shows Windows), but code is cross-platform and should run on Linux and macOS with Python installed.
- Python: 3.8 or later recommended.
- Dependencies: the project requires at least the `cryptography` package. Install with:

```bash
python -m pip install -r requirements.txt
```

- Optional development tools: `virtualenv` for isolated environments, `pip-tools` or similar for lockfiles, and PyInstaller if you intend to build an executable GUI.

Hardware

- Any modern x86-64 machine with at least 2 GB RAM is sufficient for encrypting typical files. For very large files, ensure sufficient disk space and memory. CPU and RAM requirements scale with file size and concurrency; encryption is CPU-bound for the symmetric encryption and negligible for small files.

Implementation steps (high-level)

1. Create a Python virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/Scripts/activate     # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

Note: your shell in Windows may differ — in PowerShell use `.\\.venv\\Scripts\\Activate.ps1`, in CMD use `.venv\\Scripts\\activate.bat`. The repository was developed on Windows but is cross-platform.

2. Generate RSA keys (example using CLI):

```bash
python -m afencrypt.cli genkeys --priv demo/priv_demo.pem --pub demo/public_demo.pem
```

3. Encrypt a file (CLI example):

```bash
python -m afencrypt.cli encrypt --pub demo/public_demo.pem
--in demo/test_small.txt --out demo/encrypted_file.enc
```

4. Decrypt the file back (CLI example):

```bash
python -m afencrypt.cli decrypt --priv demo/priv_demo.pem
--in demo/encrypted_file.enc --out demo/decrypted_file.txt
```

5. GUI: start the GUI frontend with:

```bash
python run_gui.py
```

or run `run_gui.py` directly (it calls `afencrypt.gui.gui_main()`). The GUI will expose the same high-level functions (key generation, encrypt, decrypt) through a graphical interface.

## How to execute the software

Quick install and run steps (recommended minimal path):

1. Clone or download the repository and change into the project folder.
2. Create and enable a Python virtual environment and install dependencies:

```bash
python -m venv .venv
# Windows (Git Bash/MSYS or bash.exe environment):
source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

3a. CLI usage (examples from `README.md`):

````bash
# Generate keys
python -m afencrypt.cli genkeys --priv private.pem --pub public.pem

# Encrypt
python -m afencrypt.cli encrypt --pub public.pem --in secret.txt --out secret.txt.enc

# Decrypt
python -m afencrypt.cli decrypt --priv private.pem --in secret.txt.enc --out secret_decrypted.txt

Notes and alternatives:

- You can also use the historical top-level script `advanced_file_encryptor.py` which simply calls into the CLI:

```bash
python advanced_file_encryptor.py genkeys --priv private.pem --pub public.pem
````

- If you install the package locally (so the `afencrypt` console script is available via `pyproject.toml`), you can run the commands as:

```bash
python -m pip install .
afencrypt genkeys --priv private.pem --pub public.pem
```

- To start the GUI from the package entrypoint (if packaged) use the `run_gui.py` launcher or build the GUI executable with `build_gui.py` which runs PyInstaller.

````

3b. GUI usage:

```bash
# Start the GUI
python run_gui.py
````

When running the GUI, use the provided file pickers to select input files and keys. The GUI entrypoint is `afencrypt.gui.gui_main()` and is invoked from `run_gui.py`.

Notes on packaging and installing the CLI entrypoint

- The project includes `pyproject.toml` and a console script entry for `afencrypt`. To install the package locally and get the `afencrypt` console script:

```bash
python -m pip install .
# Then you can run:
afencrypt genkeys --priv private.pem --pub public.pem
```

- If you need a self-contained GUI executable, PyInstaller or similar tools can be used. A `build/` folder in this repository appears to contain a previously-built GUI artifact.

## References

- Repository files: `README.md`, `pyproject.toml`, `requirements.txt`, and the `afencrypt` package source files (`afencrypt/crypto.py`, `afencrypt/keys.py`, `afencrypt/cli.py`, `afencrypt/gui.py`).
- cryptography package documentation: https://cryptography.io/
- AES-GCM and RSA-OAEP algorithm descriptions and best practices (see the cryptography docs and NIST guidelines).

Developer notes and internals (useful when writing tests or extending the project)

- File header format used by `afencrypt.crypto.encrypt_file` and `decrypt_file`:

  - `HEADER_MAGIC` = `b'AFETv1'` (6 bytes)
  - 4-byte big-endian unsigned integer: length of the RSA-wrapped AES key
  - `encrypted_aes_key` (variable length; size read from the 4-byte length)
  - `nonce` (12 bytes; `NONCE_SIZE`)
  - `ciphertext` (file payload)
  - `tag` (16 bytes, AES-GCM authentication tag appended to the end of the file)

- Important constants defined in source:

  - `AES_KEY_SIZE = 32` (bytes — AES-256)
  - `NONCE_SIZE = 12` (bytes — GCM nonce)
  - `CHUNK_SIZE = 64 * 1024` (read/write chunking used to stream files)
  - `RSA_KEY_SIZE = 4096` (bits — key generation default in `keys.generate_rsa_keypair`)

- Behavior and error modes:

  - Decryption validates the GCM tag; tampering with the ciphertext will raise `cryptography.exceptions.InvalidTag` (see `tests/test_tamper.py`).
  - The GUI and CLI accept an optional passphrase when generating private keys, but the README notes this is not recommended for the demo flow.
  - `afencrypt.crypto.OperationCancelled` is raised when a user cancels a long-running operation via the GUI cancel button (the GUI passes a `threading.Event` to the crypto functions).

- Test commands:

```bash
python -m pip install -r requirements.txt
python -m pip install pytest
pytest -q tests
```

- Tamper demo: `flip.py` demonstrates flipping a byte in an encrypted file to observe a decryption failure (useful for demo slides or testing integrity checks).

- Packaging notes (PyInstaller GUI build):

- Use the included `build_gui.py` helper which invokes PyInstaller with `--onefile --noconsole` to produce `dist/afencrypt_gui.exe` on Windows. The helper uses your active Python interpreter and PyInstaller installation.

```bash
python build_gui.py
```

Security note

- Private keys should be protected. The `keys.generate_rsa_keypair` helper attempts to set file permissions (`chmod 0o600`) when possible; on Windows this is a no-op but storing private keys in a secure folder or using OS keystores is recommended for production.

--

If you'd like, I can:

- Insert real screenshots you provide into the `docs/Documentation.md` with captions.
- Generate a PDF from this Markdown.
- Create a short `docs/QUICKSTART.md` with one-page CLI and GUI quick steps and copyable commands.

## Algorithms and How it Works

This section explains the cryptographic algorithms used, their roles, and how the implementation composes them into a secure, streamable file encryption format.

1. Hybrid design overview

- The project uses a hybrid cryptosystem: a randomly-generated symmetric key (AES-GCM) encrypts the bulk file data, and an asymmetric RSA keypair encrypts (wraps) that symmetric key. This gives the best of both worlds: fast symmetric bulk encryption and convenient public-key key distribution.

2. Symmetric primitive: AES-GCM (AES-256-GCM)

- AES (Advanced Encryption Standard) is used in Galois/Counter Mode (GCM). The implementation uses a 256-bit AES key (`AES_KEY_SIZE = 32`). GCM provides both confidentiality (encryption) and integrity/authenticity (via a 16-byte authentication tag).
- Nonce/IV: GCM requires a unique nonce for each encryption under the same key. The code uses 12-byte nonces (`NONCE_SIZE = 12`) which is the recommended size for AES-GCM for best performance and simplicity.
- Associated Authenticated Data (AAD): The implementation authenticates the file header (magic, wrapped key length, wrapped key, nonce) using AAD so header tampering is detected during decryption.
- Tag: The GCM tag (16 bytes) is written at the end of the encrypted file. During decryption the tag is used to verify integrity; if verification fails the library raises `cryptography.exceptions.InvalidTag`.

Why AES-GCM here:

- Very fast for large files and widely supported. Hardware acceleration (AES-NI) makes AES-GCM efficient on modern CPUs.

Risks and mitigations:

- Never reuse a nonce for the same AES key; reuse breaks GCM security. The implementation generates a fresh random nonce per encryption and a fresh AES key per file.
- Use a secure RNG (the code uses `secrets.token_bytes`) to generate keys and nonces.

3. Asymmetric primitive: RSA-OAEP (for key wrapping)

- RSA-OAEP (Optimal Asymmetric Encryption Padding) wraps the AES key. The code uses MGF1 with SHA-256 for the OAEP parameters (via the cryptography library's OAEP/MGF1 + SHA256 defaults).
- RSA key size: `RSA_KEY_SIZE = 4096` bits by default in `keys.generate_rsa_keypair`. This provides strong security but is more computationally expensive than 2048-bit keys.

Why RSA-OAEP:

- OAEP is a secure padding scheme for RSA that protects against chosen-ciphertext attacks when used correctly. It is intended to encrypt small payloads (like symmetric keys).

Risks and mitigations:

- RSA operations are slow; they are used only for wrapping a single AES key (small payload) rather than for streaming large data.

4. File format (byte layout)

The encrypted file layout is intentionally compact and authenticated. Byte layout (in order):

- HEADER_MAGIC (6 bytes): ASCII marker `AFETv1` used to recognize file type and version.
- 4-byte big-endian unsigned integer: length L of the RSA-wrapped AES key
- encrypted_aes_key (L bytes): RSA-OAEP ciphertext that unwraps to the AES key
- nonce (12 bytes): AES-GCM nonce used for payload encryption
- ciphertext (variable): AES-GCM ciphertext of the plaintext payload streamed chunk-by-chunk
- tag (16 bytes): AES-GCM authentication tag appended at file end

Implementation notes:

- The header (everything up to and including the nonce) is included as AAD when creating the AES-GCM cipher so the header is integrity-protected as well.

5. High-level pseudocode

Encrypt (high-level):

- generate aes_key = random_bytes(AES_KEY_SIZE)
- generate nonce = random_bytes(NONCE_SIZE)
- encrypted_aes_key = RSA_public.encrypt(aes_key, OAEP(MGF1(SHA256), SHA256))
- header = HEADER_MAGIC || pack_be_uint32(len(encrypted_aes_key)) || encrypted_aes_key || nonce
- init AES-GCM encryptor with aes_key and nonce
- encryptor.authenticate_additional_data(header)
- write header to output file
- for each chunk read from input file:
  - ct = encryptor.update(chunk)
  - write ct to output
- final_ct = encryptor.finalize()
- write final_ct (if any)
- write encryptor.tag (16 bytes) to output

Decrypt (high-level):

- read and verify HEADER_MAGIC
- read 4-byte length L and then read encrypted_aes_key (L bytes)
- read nonce (12 bytes)
- compute file positions to find tag (last 16 bytes of file)
- read tag
- aes_key = RSA_private.decrypt(encrypted_aes_key, OAEP(MGF1(SHA256), SHA256))
- init AES-GCM decryptor with aes_key, nonce and tag
- decryptor.authenticate_additional_data(header)
- stream ciphertext (all bytes between header end and tag offset) through decryptor.update() and write plaintext
- call decryptor.finalize() which verifies tag; on failure raises `InvalidTag`

6. Streaming, progress, and cancellation

- The implementation streams file contents with a chunk size (`CHUNK_SIZE = 64 * 1024`) to keep memory usage bounded. This means even very large files are processed with constant memory: memory O(CHUNK_SIZE).
- A `progress_callback(processed_bytes, total_bytes)` is supported to allow the GUI to update a progress bar.
- A `cancel_event` (a `threading.Event`) is checked periodically; if set, the implementation raises `OperationCancelled` to abort safely.

7. Tamper detection and error modes

- Any modification to header, ciphertext, or tag causes AES-GCM verification to fail and raises `cryptography.exceptions.InvalidTag` during `decryptor.finalize()`.
- Truncated files (missing tag or missing wrapped key bytes) are detected and cause immediate errors when reading the header or the tag.

8. Performance and complexity

- Symmetric AES-GCM encryption/decryption: O(n) in file size with small constant factors; CPU-bound but highly optimized and often hardware-accelerated.
- RSA wrap/unwrap: O(k^3) arithmetic complexity in key size (roughly), but applied to a single small message (the AES key). Practically the RSA operation time is negligible relative to encrypting a very large file, but noticeable compared to symmetric operations for many small files.

9. Security considerations and recommendations

- Key generation: use `secrets.token_bytes` (or OS-provided CSPRNG) for AES key and nonce generation.
- Nonce uniqueness: never reuse a (AES key, nonce) pair. The implementation ensures a fresh AES key per file and a fresh nonce per encryption, avoiding reuse.
- Private key protection: keep private keys secure (file permissions, dedicated hardware, or OS keystores). The helper sets `chmod 0o600` when possible.
- Passphrases: the code supports optional passphrases for private keys but a proper KDF (PBKDF2/scrypt/Argon2) with salt should be used when deriving keys from passwords (not implemented by default for demo simplicity).
- Size/versioning: include `HEADER_MAGIC` and consider bumping version bytes if you change file format in the future; code checks the header magic and will reject mismatches.

10. Common edge cases and handling

- Corrupt file (wrong magic, too-short header, truncated tag): code checks lengths and raises clear exceptions.
- Wrong private key or incorrect passphrase: RSA decrypt will fail or produce an incorrect AES key causing GCM tag verification to fail during decrypt — manifests as `InvalidTag`.
- Cancellation: the GUI sets a `threading.Event` to request cancellation; the crypto functions check the event between chunk reads and raise `OperationCancelled` to allow UI to clean up.

## Notes & Next steps

- Replace the screenshot placeholders by taking screenshots with the demo files in `demo/` and copying images to `docs/images/`.
- Consider adding a small `docs/USAGE.md` with step-by-step GUI screenshots for non-technical users.
- If you want, I can (a) insert screenshots you provide into this document, (b) create a printable PDF, or (c) produce a shorter one-page executive summary.

---

(End of Documentation)
