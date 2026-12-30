"""Email and password accounts. Only a salted scrypt hash of each password is stored."""
import hashlib
import hmac
import os
import re
import sqlite3

from database.db_manager import connect

EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


def _hash(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)


def register(email: str, password: str) -> str:
    """Return an error message, or an empty string when the account was created."""
    email = email.strip().lower()
    if not EMAIL.fullmatch(email):
        return "Enter a valid email address."
    if len(password) < 8:
        return "Use at least 8 characters for the password."
    salt = os.urandom(16)
    try:
        with connect() as db:
            db.execute("INSERT INTO users(email, salt, password_hash) VALUES (?, ?, ?)",
                       (email, salt, _hash(password, salt)))
    except sqlite3.IntegrityError:
        return "This email already has an account. Sign in instead."
    return ""


def verify(email: str, password: str) -> bool:
    with connect() as db:
        row = db.execute("SELECT salt, password_hash FROM users WHERE email = ?",
                         (email.strip().lower(),)).fetchone()
    return bool(row) and hmac.compare_digest(row[1], _hash(password, row[0]))
