"""
jerico.constants
~~~~~~~~~~~~~~~~
All configuration is loaded from the project-root ``.env`` file.
A ``.env.example`` template is committed to the repository; the real
``.env`` (which may contain tuned parameters) is git-ignored.

If a variable is absent from ``.env`` the hard-coded default below is used,
so the app works out-of-the-box without any ``.env`` present.
"""

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Load .env from the project root (two levels up from this file)
# ---------------------------------------------------------------------------
try:
    from dotenv import load_dotenv
    _env_path = Path(__file__).resolve().parent.parent / ".env"
    load_dotenv(dotenv_path=_env_path, override=False)
except ImportError:
    # python-dotenv is optional; fall back to OS environment / defaults
    pass


def _int(key: str, default: int) -> int:
    try:
        return int(os.environ.get(key, default))
    except (ValueError, TypeError):
        return default


def _str(key: str, default: str) -> str:
    return os.environ.get(key, default)


def _font(key: str, default: tuple) -> tuple:
    """Parse  "Family,size"  or  "Family,size,style"  into a tuple."""
    raw = os.environ.get(key)
    if not raw:
        return default
    parts = [p.strip() for p in raw.split(",")]
    try:
        parts[1] = int(parts[1])
    except (IndexError, ValueError):
        return default
    return tuple(parts)


# ---------------------------------------------------------------------------
# File format
# ---------------------------------------------------------------------------
MAGIC   = b"JRCO"
VERSION = 0x01

SALT_OFFSET  = 5
IV_OFFSET    = 37
CTLEN_OFFSET = 49
DATA_OFFSET  = 53

SALT_LEN = _int("SALT_LEN", 32)
IV_LEN   = _int("IV_LEN",   12)
TAG_LEN  = _int("TAG_LEN",  16)
KEY_LEN  = _int("KEY_LEN",  32)

MIN_FILE_SIZE = DATA_OFFSET + TAG_LEN

# ---------------------------------------------------------------------------
# Argon2id parameters
# ---------------------------------------------------------------------------
ARGON2_TIME_COST   = _int("ARGON2_TIME_COST",   3)
ARGON2_MEMORY_COST = _int("ARGON2_MEMORY_COST", 65536)
ARGON2_PARALLELISM = _int("ARGON2_PARALLELISM", 4)

# ---------------------------------------------------------------------------
# UI theme
# ---------------------------------------------------------------------------
DARK_BG   = _str("DARK_BG",   "#0d0d0d")
PANEL_BG  = _str("PANEL_BG",  "#141414")
ACCENT    = _str("ACCENT",    "#c8a96e")
TEXT_FG   = _str("TEXT_FG",   "#e8e0d0")
MUTED_FG  = _str("MUTED_FG",  "#5a5248")
BORDER    = _str("BORDER",    "#2a2520")
SELECT_BG = _str("SELECT_BG", "#3a3028")

# ---------------------------------------------------------------------------
# UI fonts
# ---------------------------------------------------------------------------
FONT_MONO  = _font("FONT_MONO",  ("Courier New", 11))
FONT_UI    = _font("FONT_UI",    ("Georgia", 10))
FONT_TITLE = _font("FONT_TITLE", ("Georgia", 13, "bold"))
FONT_SMALL = _font("FONT_SMALL", ("Courier New", 9))
FONT_TINY  = _font("FONT_TINY",  ("Courier New", 8))

# ---------------------------------------------------------------------------
# Window geometry
# ---------------------------------------------------------------------------
WINDOW_SIZE = _str("WINDOW_SIZE", "820x580")
WINDOW_MIN  = (
    _int("WINDOW_MIN_W", 600),
    _int("WINDOW_MIN_H", 400),
)

# ---------------------------------------------------------------------------
# Failed-attempt wipe behaviour
# ---------------------------------------------------------------------------
MAX_FAILED_ATTEMPTS = _int("MAX_FAILED_ATTEMPTS", 5)
WIPE_TEXT           = _str("WIPE_TEXT", "Hello friend")

