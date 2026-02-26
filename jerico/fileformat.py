"""
jerico.fileformat
~~~~~~~~~~~~~~~~~
Serialize / deserialize the Jerico binary (.jrco) format.

Binary layout
-------------
Offset  Len   Field
------  ----  ----------------------------
0       4     Magic bytes  b"JRCO"
4       1     Version      0x01
5       32    Argon2id salt
37      12    AES-GCM IV (nonce)
49      4     Ciphertext length  (big-endian uint32)
53      N     Ciphertext
53+N    16    AES-GCM authentication tag

Total minimum size: 53 + 0 + 16 = 69 bytes (empty plaintext).
"""

import struct

from .constants import (
    MAGIC, VERSION,
    SALT_LEN, IV_LEN, TAG_LEN,
    SALT_OFFSET, IV_OFFSET, CTLEN_OFFSET, DATA_OFFSET,
    MIN_FILE_SIZE,
)


def pack(salt: bytes, iv: bytes, ciphertext: bytes, tag: bytes) -> bytes:
    """
    Serialize crypto components into the Jerico binary format.

    Parameters
    ----------
    salt, iv, ciphertext, tag : bytes

    Returns
    -------
    bytes  Complete file blob ready to write to disk.
    """
    ct_len = struct.pack(">I", len(ciphertext))
    return MAGIC + bytes([VERSION]) + salt + iv + ct_len + ciphertext + tag


def unpack(data: bytes) -> tuple[bytes, bytes, bytes, bytes]:
    """
    Deserialize a Jerico binary blob.

    Parameters
    ----------
    data : bytes  Raw file contents.

    Returns
    -------
    (salt, iv, ciphertext, tag)  Each element is bytes.

    Raises
    ------
    ValueError  On any structural inconsistency (bad magic, wrong version,
                length mismatch).
    """
    if len(data) < MIN_FILE_SIZE:
        raise ValueError("File too short to be a valid Jerico note.")

    if data[:4] != MAGIC:
        raise ValueError("Not a Jerico file (bad magic bytes).")

    if data[4] != VERSION:
        raise ValueError(f"Unsupported file version: {data[4]:#x}")

    salt   = data[SALT_OFFSET : SALT_OFFSET + SALT_LEN]
    iv     = data[IV_OFFSET   : IV_OFFSET   + IV_LEN]
    ct_len = struct.unpack(">I", data[CTLEN_OFFSET : DATA_OFFSET])[0]

    expected_total = DATA_OFFSET + ct_len + TAG_LEN
    if len(data) != expected_total:
        raise ValueError(
            "File length mismatch – file may be truncated or tampered."
        )

    ct  = data[DATA_OFFSET             : DATA_OFFSET + ct_len]
    tag = data[DATA_OFFSET + ct_len    : DATA_OFFSET + ct_len + TAG_LEN]
    return salt, iv, ct, tag
