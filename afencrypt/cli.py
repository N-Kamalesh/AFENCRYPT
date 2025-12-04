import argparse
from .keys import generate_rsa_keypair
from .crypto import encrypt_file, decrypt_file
from . import gui


def main(argv=None):
    parser = argparse.ArgumentParser(description="Advanced File Encryption Tool (Hybrid AES-GCM + RSA-OAEP)")
    sub = parser.add_subparsers(dest='cmd')

    g = sub.add_parser('genkeys', help='Generate RSA keypair')
    g.add_argument('--priv', required=True, help='Private key output path (PEM)')
    g.add_argument('--pub', required=True, help='Public key output path (PEM)')
    g.add_argument('--passphrase', required=False, help='Optional passphrase for private key (NOT RECOMMENDED for demo)')

    e = sub.add_parser('encrypt', help='Encrypt a file using recipient public key')
    e.add_argument('--pub', required=True, help='Recipient public key (PEM)')
    e.add_argument('--in', dest='infile', required=True, help='Input file to encrypt')
    e.add_argument('--out', dest='outfile', required=True, help='Output encrypted file (.enc)')

    d = sub.add_parser('decrypt', help='Decrypt a file using your private key')
    d.add_argument('--priv', required=True, help='Your private key (PEM)')
    d.add_argument('--passphrase', required=False, help='Passphrase if private key is encrypted')
    d.add_argument('--in', dest='infile', required=True, help='Input .enc file to decrypt')
    d.add_argument('--out', dest='outfile', required=True, help='Output plaintext file')

    args = parser.parse_args(argv)
    if args.cmd == 'genkeys':
        passphrase = args.passphrase.encode() if args.passphrase else None
        generate_rsa_keypair(args.priv, args.pub, passphrase)
    elif args.cmd == 'encrypt':
        encrypt_file(args.infile, args.outfile, args.pub)
    elif args.cmd == 'decrypt':
        passphrase = args.passphrase.encode() if args.passphrase else None
        try:
            decrypt_file(args.infile, args.outfile, args.priv, passphrase)
        except Exception as e:
            print(f"[!] Error: {e}")
    elif args.cmd == 'gui':
        # Launch the GUI (blocks until closed)
        gui.gui_main()
    else:
        parser.print_help()
