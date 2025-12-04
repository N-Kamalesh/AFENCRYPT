#!/usr/bin/env python3
"""Compatibility thin-wrapper for the refactored `afencrypt` package.

This file preserves the original top-level entrypoint: running
`python advanced_file_encryptor.py <cmd>` will invoke `afencrypt.cli.main()`.
"""

from afencrypt.cli import main


if __name__ == '__main__':
    main()
