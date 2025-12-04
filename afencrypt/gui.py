import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from tkinter import ttk
from threading import Thread, Event
import time
import os

from .keys import generate_rsa_keypair, load_public_key, load_private_key
from .crypto import encrypt_file, decrypt_file, OperationCancelled


def _choose_file(title, save=False, defaultextension=None):
    if save:
        return filedialog.asksaveasfilename(title=title, defaultextension=defaultextension)
    return filedialog.askopenfilename(title=title)


def gui_main():
    root = tk.Tk()
    root.title('Hybrid AES-GCM & RSA-OAEP Encryptor')
    root.minsize(360, 220)

    # Use ttk themed widgets for a cleaner look
    style = ttk.Style(root)
    try:
        style.theme_use('clam')
    except Exception:
        pass

    frame = ttk.Frame(root, padding=12)
    frame.pack(fill='both', expand=True)

    def genkeys():
        priv = _choose_file('Save Private Key As', save=True, defaultextension='.pem')
        if not priv:
            return
        pub = _choose_file('Save Public Key As', save=True, defaultextension='.pem')
        if not pub:
            return
        passphrase = simpledialog.askstring('Passphrase', 'Optional passphrase for private key (leave blank for none):', show='*')
        pass_bytes = passphrase.encode() if passphrase else None
        try:
            generate_rsa_keypair(priv, pub, pass_bytes)
            update_status(f'Keypair created: {os.path.basename(priv)}, {os.path.basename(pub)}')
            messagebox.showinfo('Success', f'Keypair generated:\nPrivate: {priv}\nPublic: {pub}')
        except Exception as e:
            messagebox.showerror('Error', str(e))

    cancel_event = None

    def encrypt():
        pub = _choose_file('Select Recipient Public Key')
        if not pub:
            return
        infile = _choose_file('Select Input File to Encrypt')
        if not infile:
            return
        outfile = _choose_file('Save Encrypted File As', save=True, defaultextension='.enc')
        if not outfile:
            return
        # Background worker to avoid blocking UI
        progress['value'] = 0
        btn_set_state('disabled')
        update_status(f'Encrypting {os.path.basename(infile)}...')

        # elapsed/eta
        start_time = None
        elapsed_var.set('Elapsed: 0.0s')
        eta_var.set('ETA: --')

        def on_progress(processed, total):
            nonlocal start_time
            if start_time is None:
                start_time = time.time()
            now = time.time()
            elapsed = now - start_time
            pct = int((processed / total) * 100) if total > 0 else 0
            rate = processed / elapsed if elapsed > 0 else 0
            remaining = total - processed
            eta = remaining / rate if rate > 0 else None
            root.after(0, lambda: progress.configure(value=pct))
            root.after(0, lambda: elapsed_var.set(f'Elapsed: {elapsed:.1f}s'))
            root.after(0, lambda: eta_var.set(f'ETA: {eta:.1f}s' if eta is not None else 'ETA: --'))

        def worker():
            nonlocal cancel_event
            cancel_event = Event()
            try:
                encrypt_file(infile, outfile, pub, progress_callback=on_progress, cancel_event=cancel_event)
                root.after(0, lambda: messagebox.showinfo('Success', f'Encrypted:\n{infile} -> {outfile}'))
                root.after(0, lambda: update_status('Encryption completed'))
            except Exception as e:
                if isinstance(e, OperationCancelled):
                    root.after(0, lambda: messagebox.showinfo('Cancelled', 'Encryption cancelled by user'))
                    root.after(0, lambda: update_status('Encryption cancelled'))
                else:
                    root.after(0, (lambda msg=str(e): messagebox.showerror('Error', msg)))
                    root.after(0, lambda: update_status('Error during encryption'))
            finally:
                # reset UI (buttons + progress/labels) on the main thread
                root.after(0, lambda: btn_set_state('normal'))
                root.after(0, lambda: progress.configure(value=0))
                root.after(0, lambda: elapsed_var.set('Elapsed: 0.0s'))
                root.after(0, lambda: eta_var.set('ETA: --'))
                # clear cancel_event reference
                cancel_event = None

        Thread(target=worker, daemon=True).start()

    def decrypt():
        priv = _choose_file('Select Your Private Key')
        if not priv:
            return
        passphrase = simpledialog.askstring('Passphrase', 'Passphrase for private key (leave blank if none):', show='*')
        pass_bytes = passphrase.encode() if passphrase else None
        infile = _choose_file('Select Encrypted File (.enc)')
        if not infile:
            return
        outfile = _choose_file('Save Decrypted File As', save=True)
        if not outfile:
            return
        progress['value'] = 0
        btn_set_state('disabled')
        update_status(f'Decrypting {os.path.basename(infile)}...')

        # elapsed/eta
        start_time = None
        elapsed_var.set('Elapsed: 0.0s')
        eta_var.set('ETA: --')

        def on_progress(processed, total):
            nonlocal start_time
            if start_time is None:
                start_time = time.time()
            now = time.time()
            elapsed = now - start_time
            pct = int((processed / total) * 100) if total > 0 else 0
            rate = processed / elapsed if elapsed > 0 else 0
            remaining = total - processed
            eta = remaining / rate if rate > 0 else None
            root.after(0, lambda: progress.configure(value=pct))
            root.after(0, lambda: elapsed_var.set(f'Elapsed: {elapsed:.1f}s'))
            root.after(0, lambda: eta_var.set(f'ETA: {eta:.1f}s' if eta is not None else 'ETA: --'))

        def worker():
            nonlocal cancel_event
            cancel_event = Event()
            try:
                decrypt_file(infile, outfile, priv, pass_bytes, progress_callback=on_progress, cancel_event=cancel_event)
                root.after(0, lambda: messagebox.showinfo('Success', f'Decrypted:\n{infile} -> {outfile}'))
                root.after(0, lambda: update_status('Decryption completed'))
            except Exception as e:
                if isinstance(e, OperationCancelled):
                    root.after(0, lambda: messagebox.showinfo('Cancelled', 'Decryption cancelled by user'))
                    root.after(0, lambda: update_status('Decryption cancelled'))
                else:
                    root.after(0, (lambda msg=str(e): messagebox.showerror('Error', msg)))
                    root.after(0, lambda: update_status('Error during decryption'))
            finally:
                root.after(0, lambda: btn_set_state('normal'))
                root.after(0, lambda: progress.configure(value=0))
                root.after(0, lambda: elapsed_var.set('Elapsed: 0.0s'))
                root.after(0, lambda: eta_var.set('ETA: --'))
                cancel_event = None

        Thread(target=worker, daemon=True).start()

    header = ttk.Label(frame, text='Hybrid AES-GCM & RSA-OAEP Encryptor', font=('Arial', 16, 'bold'))
    header.grid(row=0, column=0, columnspan=3, pady=(0, 8))

    btn_frame = ttk.Frame(frame)
    btn_frame.grid(row=1, column=0, columnspan=3, sticky='ew', pady=6)
    btn_gen = ttk.Button(btn_frame, text='Generate Keypair', command=genkeys)
    btn_enc = ttk.Button(btn_frame, text='Encrypt File', command=encrypt)
    btn_dec = ttk.Button(btn_frame, text='Decrypt File', command=decrypt)
    btn_gen.grid(row=0, column=0, padx=6, pady=6, sticky='ew')
    btn_enc.grid(row=0, column=1, padx=6, pady=6, sticky='ew')
    btn_dec.grid(row=0, column=2, padx=6, pady=6, sticky='ew')

    # make columns expand evenly
    btn_frame.columnconfigure(0, weight=1)
    btn_frame.columnconfigure(1, weight=1)
    btn_frame.columnconfigure(2, weight=1)

    def btn_set_state(state):
        for b in (btn_gen, btn_enc, btn_dec):
            b.configure(state=state)

    # status bar and file info
    status_var = tk.StringVar(value='Ready')
    def update_status(msg: str):
        status_var.set(msg)

    progress = ttk.Progressbar(frame, orient='horizontal', mode='determinate')
    progress.grid(row=2, column=0, columnspan=3, sticky='ew', pady=(8, 0))

    info_frame = ttk.Frame(frame)
    info_frame.grid(row=3, column=0, columnspan=3, sticky='ew', pady=(6, 0))
    elapsed_var = tk.StringVar(value='Elapsed: 0.0s')
    eta_var = tk.StringVar(value='ETA: --')
    ttk.Label(info_frame, textvariable=elapsed_var).pack(side='left', padx=6)
    ttk.Label(info_frame, textvariable=eta_var).pack(side='right', padx=6)

    ctrl_frame = ttk.Frame(frame)
    ctrl_frame.grid(row=4, column=0, columnspan=3, sticky='ew', pady=(8, 0))
    btn_cancel = ttk.Button(ctrl_frame, text='Cancel', command=lambda: cancel_event.set() if cancel_event else None)
    btn_quit = ttk.Button(ctrl_frame, text='Quit', command=root.destroy)
    btn_cancel.pack(side='left')
    btn_quit.pack(side='right')

    status_bar = ttk.Label(root, textvariable=status_var, relief='sunken', anchor='w', padding=(6,2))
    status_bar.pack(side='bottom', fill='x')

    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)

    root.mainloop()
