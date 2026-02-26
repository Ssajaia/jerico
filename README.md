# Jerico

Minimal offline encrypted notepad.

```
AES-256-GCM  ·  Argon2id  ·  Custom binary format  ·  Tkinter GUI
```

---

## Project layout

```
jerico/
├── main.py               ← entry point  (python main.py)
├── requirements.txt
├── .env.example          ← copy to .env and customise
├── .gitignore
└── jerico/
    ├── __init__.py       ← package root, exposes App
    ├── constants.py      ← loads all config from .env with safe defaults
    ├── crypto.py         ← Argon2id KDF + AES-256-GCM
    ├── fileformat.py     ← .jrco binary pack / unpack
    ├── dialogs.py        ← password prompts and confirmations
    ├── editor.py         ← EditorFrame (tk.Text wrapper)
    └── app.py            ← App  (main window, wires everything)
```

---

## Quick start

```bash
# 1. Clone
git clone https://github.com/your-username/jerico.git
cd jerico

# 2. Create and activate a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure (optional – defaults work out of the box)
cp .env.example .env
# edit .env as needed

# 5. Run
python main.py
```

---

## Configuration via `.env`

All tunable parameters live in `.env` (git-ignored).  
The committed `.env.example` documents every available variable.

| Variable | Default | Description |
|---|---|---|
| `ARGON2_TIME_COST` | `3` | Argon2id iterations |
| `ARGON2_MEMORY_COST` | `65536` | Memory in KiB (64 MiB) |
| `ARGON2_PARALLELISM` | `4` | Parallel threads |
| `SALT_LEN` | `32` | Salt length in bytes |
| `IV_LEN` | `12` | AES-GCM nonce length |
| `TAG_LEN` | `16` | GCM auth-tag length |
| `KEY_LEN` | `32` | AES key length (256-bit) |
| `DARK_BG` | `#0d0d0d` | Editor background |
| `ACCENT` | `#c8a96e` | Accent / cursor colour |
| `FONT_MONO` | `Courier New,11` | Editor font |
| `WINDOW_SIZE` | `820x580` | Initial window size |
| `WINDOW_MIN_W/H` | `600` / `400` | Minimum window size |

> ⚠️ Only adjust `SALT_LEN`, `IV_LEN`, `TAG_LEN`, `KEY_LEN` if you understand
> the implications. Changing them breaks compatibility with existing `.jrco` files.

---

## `.jrco` binary format

| Offset | Len | Field |
|--------|-----|-------|
| 0 | 4 | Magic `JRCO` |
| 4 | 1 | Version `0x01` |
| 5 | 32 | Argon2id salt |
| 37 | 12 | AES-GCM IV (nonce) |
| 49 | 4 | Ciphertext length (BE uint32) |
| 53 | N | Ciphertext |
| 53+N | 16 | AES-GCM authentication tag |

---

## Keyboard shortcuts

| Keys | Action |
|------|--------|
| `Ctrl+N` | New note |
| `Ctrl+O` | Open… |
| `Ctrl+S` | Save |
| `Ctrl+Shift+S` | Save As… |

---

## Security properties

- Plaintext is **never written to disk**.
- A **fresh random salt and IV** are generated on every save.
- The **GCM authentication tag** detects any tampering.
- Key material is **zeroed** after use (best-effort under CPython).
- Requires **no network access**, **no admin rights**, writes **only to user-chosen paths**.
- Works correctly inside an encrypted partition.

---

## Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/your-username/jerico.git
git push -u origin main
```

`.env` is listed in `.gitignore` and will **never** be committed.
