"""
jerico.dialogs
~~~~~~~~~~~~~~
Password prompt helpers and user-confirmation dialogs.

All functions are pure GUI helpers; no crypto or I/O is performed here.
Each function that returns a password returns ``bytes`` (UTF-8 encoded)
or ``None`` if the user cancelled.
"""

from tkinter import messagebox, simpledialog


def ask_password(parent, prompt: str = "Enter password:") -> bytes | None:
    """
    Ask the user for an *existing* password (single prompt).

    Returns ``bytes`` on success, ``None`` if cancelled or empty.
    """
    pw = simpledialog.askstring("Password", prompt, show="●", parent=parent)
    if pw is None:
        return None
    if len(pw) == 0:
        messagebox.showerror("Error", "Password cannot be empty.", parent=parent)
        return None
    result = pw.encode("utf-8")
    pw = "\x00" * len(pw)   # best-effort zero
    return result


def ask_new_password(parent) -> bytes | None:
    """
    Ask the user to set a *new* password (enter + confirm).

    Returns ``bytes`` on success, ``None`` if cancelled, empty, or mismatched.
    """
    pw1 = simpledialog.askstring(
        "Set Password", "Enter new password:", show="●", parent=parent
    )
    if pw1 is None:
        return None

    pw2 = simpledialog.askstring(
        "Confirm Password", "Confirm new password:", show="●", parent=parent
    )
    if pw2 is None:
        return None

    if pw1 != pw2:
        messagebox.showerror("Error", "Passwords do not match.", parent=parent)
        pw1 = pw2 = "\x00"
        return None

    if len(pw1) == 0:
        messagebox.showerror("Error", "Password cannot be empty.", parent=parent)
        return None

    result = pw1.encode("utf-8")
    pw1 = pw2 = "\x00" * len(pw1)   # best-effort zero
    return result


def confirm_discard(parent, modified: bool) -> bool:
    """
    Return ``True`` if it is safe to discard the current buffer.

    If *modified* is ``False`` the function returns ``True`` immediately
    without prompting.
    """
    if not modified:
        return True
    return messagebox.askyesno(
        "Unsaved Changes",
        "You have unsaved changes.\nDiscard and continue?",
        default=messagebox.NO,
        parent=parent,
    )
