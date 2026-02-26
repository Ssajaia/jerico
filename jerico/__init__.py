"""
Jerico – Minimal Offline Encrypted Notepad
==========================================

Package layout
--------------
jerico/
  __init__.py   ← you are here
  constants.py  ← all magic numbers and tunable parameters
  crypto.py     ← Argon2id KDF + AES-256-GCM encrypt / decrypt
  fileformat.py ← .jrco binary pack / unpack
  dialogs.py    ← password prompts and confirmation dialogs
  editor.py     ← EditorFrame (tk.Text wrapper)
  app.py        ← App (tk.Tk subclass, main window)
"""

from .app import App

__all__ = ["App"]
__version__ = "1.0.0"
