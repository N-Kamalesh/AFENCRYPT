
import struct, os
p = "demo/encryptedfile.enc"
with open(p, "r+b") as f:
    # Read header magic
    magic = f.read(6)
    print("magic:", magic)
    # read enc key length
    key_len = struct.unpack(">I", f.read(4))[0]
    f.seek(key_len, 1)  # skip encrypted key
    nonce = f.read(12)  # skip nonce
    pos = f.tell()
    # flip first ciphertext byte (if any)
    b = f.read(1)
    if not b:
        print("no ciphertext to flip")
    else:
        f.seek(pos)
        f.write(bytes([b[0] ^ 0xFF]))
        print("flipped a byte at offset", pos)
