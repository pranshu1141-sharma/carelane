"""Password-backed staff identities, distinct from anonymous patient sessions."""
import hashlib
import hmac
import secrets
import sqlite3
import time
from pathlib import Path
from fastapi import HTTPException


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1).hex()
    return f'scrypt${salt}${digest}'


def verify_password(password: str, encoded: str) -> bool:
    try:
        method, salt, expected = encoded.split('$')
        if method != 'scrypt':
            return False
        actual = hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1).hex()
        return hmac.compare_digest(expected, actual)
    except (ValueError, TypeError):
        return False


class StaffStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS staff_users (
                    email TEXT PRIMARY KEY, password_hash TEXT NOT NULL,
                    role TEXT NOT NULL, hospital_id TEXT, active INTEGER NOT NULL DEFAULT 1);
                CREATE TABLE IF NOT EXISTS staff_sessions (
                    token_hash TEXT PRIMARY KEY, email TEXT NOT NULL REFERENCES staff_users(email),
                    expires REAL NOT NULL);
            ''')

    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        return db

    def create_user(self, email, password, role, hospital_id=None):
        if role not in ('admin', 'reception') or (role == 'reception' and not hospital_id):
            raise ValueError('Reception requires a hospital; role must be admin or reception.')
        if len(password) < 12:
            raise ValueError('Use at least 12 characters.')
        with self.connect() as db:
            db.execute('INSERT INTO staff_users(email,password_hash,role,hospital_id) VALUES(?,?,?,?)',
                       (email.strip().lower(), hash_password(password), role, hospital_id))

    def login(self, email, password, lifetime=28800):
        with self.connect() as db:
            row = db.execute('SELECT * FROM staff_users WHERE email=?', (email.strip().lower(),)).fetchone()
            if not row or not row['active'] or not verify_password(password, row['password_hash']):
                raise HTTPException(401, 'Invalid staff credentials.')
            token = secrets.token_urlsafe(32)
            db.execute('INSERT INTO staff_sessions VALUES(?,?,?)',
                       (hashlib.sha256(token.encode()).hexdigest(), row['email'], time.time() + lifetime))
            return token

    def authenticate(self, token):
        with self.connect() as db:
            row = db.execute('''SELECT u.email,u.role,u.hospital_id FROM staff_users u
                JOIN staff_sessions s ON s.email=u.email
                WHERE s.token_hash=? AND s.expires>? AND u.active=1''',
                (hashlib.sha256(token.encode()).hexdigest(), time.time())).fetchone()
        if not row:
            raise HTTPException(401, 'Staff session expired. Please sign in.')
        return dict(row)

    def require(self, token, role, hospital_id=None):
        identity = self.authenticate(token)
        if identity['role'] != role or (hospital_id is not None and identity['hospital_id'] != hospital_id):
            raise HTTPException(403, 'You do not have access to this workspace.')
        return identity

    def revoke(self, token):
        with self.connect() as db:
            db.execute('DELETE FROM staff_sessions WHERE token_hash=?',
                       (hashlib.sha256(token.encode()).hexdigest(),))
