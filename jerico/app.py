"""
jerico.app
~~~~~~~~~~
Main application window (``tk.Tk`` subclass).

Responsibilities
----------------
- Build and layout all UI chrome (topbar, toolbar, status bar).
- Wire ``EditorFrame``, dialogs, crypto, and file-format modules together.
- Implement the four user commands: New / Open / Save / Save As.
- Handle the window-close event.
- Track failed decryption attempts per file; overwrite with WIPE_TEXT
  after MAX_FAILED_ATTEMPTS consecutive failures.

This module imports from every other jerico module but contains no
crypto logic of its own.
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox

from .constants import (
    DARK_BG, PANEL_BG, ACCENT, TEXT_FG, MUTED_FG, BORDER,
    FONT_UI, FONT_TITLE, FONT_SMALL, FONT_TINY,
    WINDOW_SIZE, WINDOW_MIN,
    MAX_FAILED_ATTEMPTS, WIPE_TEXT,
)
from .crypto     import encrypt, decrypt
from .fileformat import pack, unpack
from .editor     import EditorFrame
from .dialogs    import ask_password, ask_new_password, confirm_discard


class App(tk.Tk):
    """Jerico application window."""

    def __init__(self):
        super().__init__()
        self.title("Jerico")
        self.configure(bg=DARK_BG)
        self.geometry(WINDOW_SIZE)
        self.minsize(*WINDOW_MIN)
        self.resizable(True, True)

        self._current_file: str | None = None
        # Per-file failed attempt counters  {absolute_path: int}
        self._failed_attempts: dict = {}

        self._build_ui()
        self._bind_keys()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self):
        self._build_topbar()
        self._build_toolbar()
        tk.Frame(self, bg=BORDER, height=1).pack(fill=tk.X)
        self._build_editor()
        self._build_statusbar()

    def _build_topbar(self):
        topbar = tk.Frame(self, bg=PANEL_BG, height=42)
        topbar.pack(fill=tk.X, side=tk.TOP)
        topbar.pack_propagate(False)

        tk.Label(
            topbar, text="⬡  JERICO",
            font=FONT_TITLE, fg=ACCENT, bg=PANEL_BG, padx=18,
        ).pack(side=tk.LEFT, pady=8)

        self._status_var = tk.StringVar(value="No file open")
        tk.Label(
            topbar, textvariable=self._status_var,
            font=FONT_SMALL, fg=MUTED_FG, bg=PANEL_BG,
        ).pack(side=tk.LEFT, pady=8)

    def _build_toolbar(self):
        toolbar = tk.Frame(self, bg=DARK_BG, pady=6)
        toolbar.pack(fill=tk.X, side=tk.TOP, padx=12)

        btn_cfg = dict(
            font=FONT_UI, bg=PANEL_BG, fg=TEXT_FG,
            relief=tk.FLAT, bd=0, padx=14, pady=5,
            activebackground=BORDER, activeforeground=ACCENT,
            cursor="hand2",
        )
        for label, cmd in [
            ("New",       self._cmd_new),
            ("Open…",     self._cmd_open),
            ("Save",      self._cmd_save),
            ("Save As…",  self._cmd_save_as),
        ]:
            tk.Button(toolbar, text=label, command=cmd, **btn_cfg).pack(
                side=tk.LEFT, padx=2
            )

    def _build_editor(self):
        self._editor = EditorFrame(
            self, on_modified_cb=self._on_editor_modified
        )
        self._editor.pack(fill=tk.BOTH, expand=True)

    def _build_statusbar(self):
        bar = tk.Frame(self, bg=PANEL_BG, height=24)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        bar.pack_propagate(False)

        self._info_var = tk.StringVar(value="AES-256-GCM · Argon2id")
        tk.Label(
            bar, textvariable=self._info_var,
            font=FONT_TINY, fg=MUTED_FG, bg=PANEL_BG, padx=12,
        ).pack(side=tk.RIGHT, pady=4)

    # ------------------------------------------------------------------
    # Key bindings
    # ------------------------------------------------------------------

    def _bind_keys(self):
        self.bind("<Control-n>", lambda _e: self._cmd_new())
        self.bind("<Control-o>", lambda _e: self._cmd_open())
        self.bind("<Control-s>", lambda _e: self._cmd_save())
        self.bind("<Control-S>", lambda _e: self._cmd_save_as())

    # ------------------------------------------------------------------
    # Failed-attempt tracking
    # ------------------------------------------------------------------

    def _record_failure(self, path: str):
        """
        Increment the failed-attempt counter for *path*.
        If MAX_FAILED_ATTEMPTS is reached, overwrite the file with
        WIPE_TEXT (plain UTF-8, no encryption) and reset the counter.
        """
        key = os.path.abspath(path)
        self._failed_attempts[key] = self._failed_attempts.get(key, 0) + 1

        if self._failed_attempts[key] >= MAX_FAILED_ATTEMPTS:
            try:
                with open(key, "w", encoding="utf-8") as fh:
                    fh.write(WIPE_TEXT)
            except OSError:
                pass
            self._failed_attempts[key] = 0

    def _reset_failure(self, path: str):
        """Reset the counter after a successful open."""
        key = os.path.abspath(path)
        self._failed_attempts.pop(key, None)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _set_status(self, text: str):
        self._status_var.set(text)

    def _set_info(self, text: str):
        self._info_var.set(text)

    def _on_editor_modified(self):
        fname = (
            os.path.basename(self._current_file)
            if self._current_file else "unsaved"
        )
        self._set_status(f"● {fname}")

    def _load_note(self, plaintext: bytes, filepath: str):
        """Push decrypted plaintext into the editor and update state."""
        self._editor.set_content(plaintext.decode("utf-8", errors="replace"))
        self._current_file = filepath
        self._set_status(os.path.basename(filepath))
        self._set_info(
            f"AES-256-GCM · Argon2id  ·  {os.path.abspath(filepath)}"
        )
        self._editor.focus()

    # ------------------------------------------------------------------
    # Commands
    # ------------------------------------------------------------------

    def _cmd_new(self):
        if not confirm_discard(self, self._editor.modified):
            return
        self._editor.clear()
        self._current_file = None
        self._set_status("New note (unsaved)")
        self._set_info("AES-256-GCM · Argon2id")
        self._editor.focus()

    def _cmd_open(self):
        if not confirm_discard(self, self._editor.modified):
            return

        path = filedialog.askopenfilename(
            title="Open Jerico Note",
            filetypes=[("Jerico Notes", "*.jrco"), ("All files", "*.*")],
            parent=self,
        )
        if not path:
            return

        # Read raw bytes
        try:
            with open(path, "rb") as fh:
                raw = fh.read()
        except OSError as exc:
            messagebox.showerror("Open Error", str(exc), parent=self)
            return

        # Parse binary format
        try:
            salt, iv, ct, tag = unpack(raw)
        except ValueError as exc:
            messagebox.showerror("Format Error", str(exc), parent=self)
            return

        # Ask for password
        password = ask_password(self, "Password for this note:")
        if password is None:
            return

        # Decrypt
        self._set_status("Decrypting…")
        self.update_idletasks()
        try:
            plaintext = decrypt(salt, iv, ct, tag, password)
        except ValueError:
            self._record_failure(path)
            messagebox.showerror(
                "Decryption Failed",
                "Wrong password or tampered file.",
                parent=self,
            )
            self._set_status("Open failed.")
            return
        finally:
            password = b"\x00" * len(password)

        self._reset_failure(path)
        self._load_note(plaintext, path)

    def _cmd_save(self):
        if self._current_file:
            self._do_save(self._current_file)
        else:
            self._cmd_save_as()

    def _cmd_save_as(self):
        path = filedialog.asksaveasfilename(
            title="Save Jerico Note",
            defaultextension=".jrco",
            filetypes=[("Jerico Notes", "*.jrco"), ("All files", "*.*")],
            parent=self,
        )
        if not path:
            return
        self._do_save(path)

    def _do_save(self, path: str):
        password = ask_new_password(self)
        if password is None:
            return

        # Encode content
        content   = self._editor.get_content().rstrip("\n") + "\n"
        plaintext = content.encode("utf-8")

        # Encrypt
        self._set_status("Encrypting…")
        self.update_idletasks()
        try:
            salt, iv, ct, tag = encrypt(plaintext, password)
        except Exception as exc:
            messagebox.showerror("Encryption Error", str(exc), parent=self)
            self._set_status("Save failed.")
            return
        finally:
            password = b"\x00" * len(password)

        # Serialize
        blob = pack(salt, iv, ct, tag)

        # Atomic write via temp-file rename
        tmp = path + ".tmp"
        try:
            with open(tmp, "wb") as fh:
                fh.write(blob)
            os.replace(tmp, path)
        except OSError as exc:
            messagebox.showerror("Write Error", str(exc), parent=self)
            self._set_status("Save failed.")
            try:
                os.unlink(tmp)
            except OSError:
                pass
            return

        # Update state
        self._current_file = path
        self._editor.mark_clean()
        self._set_status(os.path.basename(path))
        self._set_info(
            f"AES-256-GCM · Argon2id  ·  {os.path.abspath(path)}"
        )

    # ------------------------------------------------------------------
    # Window close
    # ------------------------------------------------------------------

    def _on_close(self):
        if confirm_discard(self, self._editor.modified):
            self.destroy()
