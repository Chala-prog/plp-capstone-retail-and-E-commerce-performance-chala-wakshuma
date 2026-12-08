"""Shared helpers."""
import os, secrets, sqlite3
from config import SALT_FILE, DB_PATH

def get_salt() -> str:
    """Pseudonymisation salt: env var RETAIL_SALT, else a random per-machine .salt file (git-ignored)."""
    if os.environ.get("RETAIL_SALT"):
        return os.environ["RETAIL_SALT"]
    if not SALT_FILE.exists():
        SALT_FILE.write_text(secrets.token_hex(16))
    return SALT_FILE.read_text().strip()

def connect():
    return sqlite3.connect(DB_PATH)
