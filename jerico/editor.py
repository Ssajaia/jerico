"""
jerico.editor
~~~~~~~~~~~~~
The main text-editing widget and its thin state wrapper.

``EditorFrame`` is a ``tk.Frame`` subclass that owns:
  - the ``tk.Text`` widget
  - a vertical scrollbar
  - the *modified* flag

It exposes a small, intentional API so that ``App`` never touches
the underlying ``tk.Text`` directly.
"""

import tkinter as tk

from .constants import (
    DARK_BG, TEXT_FG, ACCENT, SELECT_BG, BORDER, PANEL_BG,
    FONT_MONO,
)


class EditorFrame(tk.Frame):
    """Scrollable text editor with an explicit *modified* flag."""

    def __init__(self, master, on_modified_cb=None, **kwargs):
        """
        Parameters
        ----------
        master         : tk widget  Parent container.
        on_modified_cb : callable   Called (with no arguments) whenever the
                         buffer transitions from clean → modified.
        """
        super().__init__(master, bg=DARK_BG, **kwargs)
        self._on_modified_cb = on_modified_cb
        self._modified = False
        self._build()

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------

    def _build(self):
        scrollbar = tk.Scrollbar(
            self,
            bg=PANEL_BG, troughcolor=DARK_BG,
            relief=tk.FLAT, bd=0, width=10,
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self._text = tk.Text(
            self,
            font=FONT_MONO,
            bg=DARK_BG, fg=TEXT_FG,
            insertbackground=ACCENT,
            selectbackground=SELECT_BG,
            selectforeground=TEXT_FG,
            relief=tk.FLAT, bd=0,
            padx=24, pady=18,
            spacing1=2, spacing3=2,
            wrap=tk.WORD,
            yscrollcommand=scrollbar.set,
            undo=True,
        )
        self._text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self._text.yview)

        self._text.bind("<<Modified>>", self._on_tk_modified)

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _on_tk_modified(self, _event=None):
        if self._text.edit_modified():
            if not self._modified:
                self._modified = True
                if self._on_modified_cb:
                    self._on_modified_cb()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def modified(self) -> bool:
        """``True`` if the buffer has unsaved changes."""
        return self._modified

    def get_content(self) -> str:
        """Return the full text content as a string."""
        return self._text.get("1.0", tk.END)

    def set_content(self, text: str):
        """Replace all text and mark the buffer as clean."""
        self._text.delete("1.0", tk.END)
        self._text.insert("1.0", text)
        self.mark_clean()

    def clear(self):
        """Clear all text and mark clean."""
        self._text.delete("1.0", tk.END)
        self.mark_clean()

    def mark_clean(self):
        """Reset the modified flag."""
        self._modified = False
        self._text.edit_modified(False)

    def focus(self):
        """Give keyboard focus to the text widget."""
        self._text.focus_set()
