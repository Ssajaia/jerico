"""
jerico.crypto
~~~~~~~~~~~~~
Key derivation (Argon2id) and symmetric encryption (AES-256-GCM).

No I/O happens here.  All functions operate purely on bytes and return bytes.
Sensitive key material is zeroed after use (best-effort under CPython).
"""

import os

try:
    from argon2.low_level import hash_secret_raw, Type
except ImportError:
    raise SystemExit(
        "Missing dependency: argon2-cffi\n"
        "Install with:  pip install argon2-cffi"
    )

try:
    from Crypto.Cipher import AES
except ImportError:
    raise SystemExit(
        "Missing dependency: pycryptodome\n"
        "Install with:  pip install pycryptodome"
    )

from .constants import (
    SALT_LEN, IV_LEN, KEY_LEN,
    ARGON2_TIME_COST, ARGON2_MEMORY_COST, ARGON2_PARALLELISM,
)


# ---------------------------------------------------------------------------
# Key derivation
# ---------------------------------------------------------------------------

def derive_key(password: bytes, salt: bytes) -> bytes:
    """
    Derive a 256-bit key from *password* and *salt* using Argon2id.

    Parameters
    ----------
    password : bytes   Raw UTF-8 encoded password.
    salt     : bytes   SALT_LEN random bytes, unique per file.

    Returns
    -------
    bytes  KEY_LEN-byte derived key.
    """
    return hash_secret_raw(
        secret      = password,
        salt        = salt,
        time_cost   = ARGON2_TIME_COST,
        memory_cost = ARGON2_MEMORY_COST,
        parallelism = ARGON2_PARALLELISM,
        hash_len    = KEY_LEN,
        type        = Type.ID,
    )


# ---------------------------------------------------------------------------
# Encrypt / Decrypt
# ---------------------------------------------------------------------------

def encrypt(plaintext: bytes, password: bytes) -> tuple[bytes, bytes, bytes, bytes]:
    """
    Encrypt *plaintext* with AES-256-GCM using a fresh random salt and IV.

    Parameters
    ----------
    plaintext : bytes   Arbitrary plaintext to protect.
    password  : bytes   Raw UTF-8 encoded password.

    Returns
    -------
    (salt, iv, ciphertext, tag)  Each element is bytes.
    """
    salt = os.urandom(SALT_LEN)
    iv   = os.urandom(IV_LEN)
    key  = derive_key(password, salt)
    try:
        cipher  = AES.new(key, AES.MODE_GCM, nonce=iv)
        ct, tag = cipher.encrypt_and_digest(plaintext)
    finally:
        key = b"\x00" * KEY_LEN   # zero key material
    return salt, iv, ct, tag


def decrypt(
    salt: bytes,
    iv: bytes,
    ciphertext: bytes,
    tag: bytes,
    password: bytes,
) -> bytes:
    """
    Decrypt and authenticate *ciphertext*.

    Parameters
    ----------
    salt, iv, ciphertext, tag : bytes  Values as returned by :func:`encrypt`.
    password                  : bytes  Raw UTF-8 encoded password.

    Returns
    -------
    bytes  Recovered plaintext.

    Raises
    ------
    ValueError  If the authentication tag does not match (wrong password
                or tampered ciphertext).
    """
    key = derive_key(password, salt)
    try:
        cipher = AES.new(key, AES.MODE_GCM, nonce=iv)
        pt     = cipher.decrypt_and_verify(ciphertext, tag)
    except ValueError:
        raise ValueError(
            "Authentication failed – wrong password or tampered file."
        )
    finally:
        key = b"\x00" * KEY_LEN   # zero key material
    return pt
