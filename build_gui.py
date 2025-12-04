"""Build a GUI-only executable (no console) using PyInstaller."""
import sys
import subprocess

ENTRY = 'run_gui.py'

def main():
    cmd = [sys.executable, '-m', 'PyInstaller', '--onefile', '--noconfirm', '--noconsole', '--name', 'afencrypt_gui', ENTRY]
    print('Running:', ' '.join(cmd))
    subprocess.check_call(cmd)
    print('GUI build finished. Check dist/afencrypt_gui.exe')

if __name__ == '__main__':
    main()
