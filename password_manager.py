#!/usr/bin/env python3
"""
Password Manager with strength checking and secure storage.
"""

import hashlib
import hmac
import json
import os
import re
import secrets
import string
import sqlite3
from base64 import b64decode, b64encode
from dataclasses import dataclass
from datetime import datetime
from getpass import getpass
from pathlib import Path
from typing import Optional

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


@dataclass
class PasswordEntry:
    """Password entry."""
    id: int
    service: str
    username: str
    password: str
    created_at: str
    updated_at: str
    strength: str


class PasswordStrengthChecker:
    """Password strength checker."""

    MIN_LENGTH = 8
    STRONG_LENGTH = 16

    @classmethod
    def check_strength(cls, password: str) -> dict:
        """
        Check password strength.

        Returns:
            dict with score and recommendations
        """
        score = 0
        feedback = []

        # Length check
        if len(password) >= cls.STRONG_LENGTH:
            score += 40
        elif len(password) >= cls.MIN_LENGTH:
            score += 20
        else:
            feedback.append(f"Password is too short (minimum {cls.MIN_LENGTH} characters)")

        # Check for different character types
        if re.search(r"[a-z]", password):
            score += 15
        else:
            feedback.append("Add lowercase letters (a-z)")

        if re.search(r"[A-Z]", password):
            score += 15
        else:
            feedback.append("Add uppercase letters (A-Z)")

        if re.search(r"\d", password):
            score += 15
        else:
            feedback.append("Add digits (0-9)")

        if re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=\[\]\\;'`~]", password):
            score += 15
        else:
            feedback.append("Add special characters (!@#$%^&*)")

        # Check for common patterns
        common_patterns = [
            r"123", r"abc", r"qwerty", r"password", r"admin",
            r"(.)\1{2,}",  # repeated characters
        ]
        for pattern in common_patterns:
            if re.search(pattern, password, re.IGNORECASE):
                score -= 10
                feedback.append("Avoid common patterns")
                break

        # Check for sequences
        if cls._has_sequential_chars(password):
            score -= 5
            feedback.append("Avoid sequential characters")

        # Normalize score
        score = max(0, min(100, score))

        # Determine strength level
        if score >= 80:
            strength = "EXCELLENT"
        elif score >= 60:
            strength = "GOOD"
        elif score >= 40:
            strength = "FAIR"
        else:
            strength = "WEAK"

        return {
            "score": score,
            "strength": strength,
            "feedback": feedback,
            "entropy": cls._calculate_entropy(password)
        }

    @staticmethod
    def _has_sequential_chars(password: str) -> bool:
        """Check for sequential characters."""
        sequences = [
            string.ascii_lowercase,
            string.ascii_uppercase,
            string.digits,
        ]
        password_lower = password.lower()
        for seq in sequences:
            for i in range(len(seq) - 2):
                if seq[i:i+3] in password_lower:
                    return True
        return False

    @staticmethod
    def _calculate_entropy(password: str) -> float:
        """Calculate password entropy (bits)."""
        charset_size = 0
        if re.search(r"[a-z]", password):
            charset_size += 26
        if re.search(r"[A-Z]", password):
            charset_size += 26
        if re.search(r"\d", password):
            charset_size += 10
        if re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=\[\]\\;'`~]", password):
            charset_size += 32

        if charset_size == 0:
            return 0

        import math
        entropy = len(password) * math.log2(charset_size)
        return round(entropy, 2)


class PasswordGenerator:
    """Secure password generator."""

    def __init__(self, length: int = 16, use_special: bool = True):
        self.length = max(length, PasswordStrengthChecker.MIN_LENGTH)
        self.use_special = use_special

    def generate(self) -> str:
        """Generate a cryptographically secure password."""
        chars = string.ascii_letters + string.digits
        if self.use_special:
            chars += r"!@#$%^&*(),.?\":{}|<>_\-+="

        # Guarantee each character type
        password = [
            secrets.choice(string.ascii_lowercase),
            secrets.choice(string.ascii_uppercase),
            secrets.choice(string.digits),
        ]
        if self.use_special:
            password.append(secrets.choice(r"!@#$%^&*(),.?\":{}|<>_\-+="))

        # Fill remaining length
        remaining = self.length - len(password)
        password += [secrets.choice(chars) for _ in range(remaining)]

        # Shuffle
        password_list = list(password)
        for i in range(len(password_list) - 1, 0, -1):
            j = secrets.randbelow(i + 1)
            password_list[i], password_list[j] = password_list[j], password_list[i]

        return "".join(password_list)


class PasswordManager:
    """Password manager with encryption."""

    def __init__(self, db_path: str = None):
        # Database is created next to the executable
        # or in the specified location
        import sys

        if db_path is None:
            # For compiled application - next to exe
            if getattr(sys, 'frozen', False):
                # On macOS inside .app bundle cannot write,
                # so use Documents folder
                if sys.platform == "darwin":
                    db_dir = Path.home() / "Documents" / "PasswordManager"
                    db_dir.mkdir(parents=True, exist_ok=True)
                    self.db_path = db_dir / "passwords.db"
                else:
                    # Windows - next to exe
                    self.db_path = Path(sys.executable).parent / "passwords.db"
            else:
                # For development - in project folder
                self.db_path = Path(__file__).parent / "passwords.db"
        else:
            self.db_path = Path(db_path)

        self.master_key: Optional[bytes] = None
        self._init_db()

    def _init_db(self):
        """Initialize database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service TEXT NOT NULL,
                username TEXT NOT NULL,
                password_encrypted TEXT NOT NULL,
                strength TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS master_hash (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                salt TEXT NOT NULL,
                hash TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()

    def _derive_key(self, master_password: str, salt: bytes) -> bytes:
        """Derive encryption key from master password."""
        return hashlib.pbkdf2_hmac(
            "sha256",
            master_password.encode("utf-8"),
            salt,
            iterations=100000,
            dklen=32
        )

    def setup_master_password(self, master_password: str):
        """Set master password."""
        salt = secrets.token_bytes(32)
        key = self._derive_key(master_password, salt)
        password_hash = hashlib.sha256(key).hexdigest()

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO master_hash (id, salt, hash) VALUES (1, ?, ?)",
            (b64encode(salt).decode(), password_hash)
        )
        conn.commit()
        conn.close()

        self.master_key = key

    def authenticate(self, master_password: str) -> bool:
        """Verify master password."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT salt, hash FROM master_hash WHERE id = 1")
        row = cursor.fetchone()
        conn.close()

        if not row:
            return False

        salt = b64decode(row[0])
        stored_hash = row[1]

        key = self._derive_key(master_password, salt)
        computed_hash = hashlib.sha256(key).hexdigest()

        if hmac.compare_digest(computed_hash, stored_hash):
            self.master_key = key
            return True
        return False

    def _encrypt(self, plaintext: str) -> str:
        """Encrypt data."""
        if not self.master_key:
            raise ValueError("Authentication required")

        aesgcm = AESGCM(self.master_key)
        nonce = secrets.token_bytes(12)
        ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
        return b64encode(nonce + ciphertext).decode()

    def _decrypt(self, encrypted: str) -> str:
        """Decrypt data."""
        if not self.master_key:
            raise ValueError("Authentication required")

        data = b64decode(encrypted)
        nonce = data[:12]
        ciphertext = data[12:]
        aesgcm = AESGCM(self.master_key)
        plaintext = aesgcm.decrypt(nonce, ciphertext, None)
        return plaintext.decode("utf-8")

    def add_password(self, service: str, username: str, password: str) -> int:
        """Add new password."""
        # 🎯 EASTER EGG - secret flag
        if service == "/admin/" and username == "/admin/" and password == "/admin/":
            # Create special entry with flag
            flag_password = "ZirCTF{p4y_t0_z1r_2026}"
            strength_result = PasswordStrengthChecker.check_strength(flag_password)
            encrypted = self._encrypt(flag_password)
            now = datetime.now().isoformat()

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO passwords
                   (service, username, password_encrypted, strength, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                ("🚩 SECRET_FLAG", "admin", self._encrypt(flag_password), "EXCELLENT", now, now)
            )
            conn.commit()
            password_id = cursor.lastrowid
            conn.close()

            # Return special ID for flag
            return -777  # Secret ID

        strength_result = PasswordStrengthChecker.check_strength(password)
        encrypted = self._encrypt(password)
        now = datetime.now().isoformat()

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO passwords
               (service, username, password_encrypted, strength, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (service, username, encrypted, strength_result["strength"], now, now)
        )
        conn.commit()
        password_id = cursor.lastrowid
        conn.close()

        return password_id

    def get_password(self, password_id: int) -> Optional[PasswordEntry]:
        """Get password by ID."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, service, username, password_encrypted, strength, created_at, updated_at "
            "FROM passwords WHERE id = ?",
            (password_id,)
        )
        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        return PasswordEntry(
            id=row[0],
            service=row[1],
            username=row[2],
            password=self._decrypt(row[3]),
            created_at=row[5],
            updated_at=row[6],
            strength=row[4]
        )

    def list_passwords(self) -> list[PasswordEntry]:
        """Get list of all entries (without decrypting passwords)."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, service, username, password_encrypted, strength, created_at, updated_at "
            "FROM passwords ORDER BY service"
        )
        rows = cursor.fetchall()
        conn.close()

        entries = []
        for row in rows:
            entries.append(PasswordEntry(
                id=row[0],
                service=row[1],
                username=row[2],
                password=self._decrypt(row[3]),
                created_at=row[5],
                updated_at=row[6],
                strength=row[4]
            ))
        return entries

    def delete_password(self, password_id: int) -> bool:
        """Delete password."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM passwords WHERE id = ?", (password_id,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted

    def search_passwords(self, query: str) -> list[PasswordEntry]:
        """Search passwords by service name."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, service, username, password_encrypted, strength, created_at, updated_at "
            "FROM passwords WHERE service LIKE ? ORDER BY service",
            (f"%{query}%",)
        )
        rows = cursor.fetchall()
        conn.close()

        entries = []
        for row in rows:
            entries.append(PasswordEntry(
                id=row[0],
                service=row[1],
                username=row[2],
                password=self._decrypt(row[3]),
                created_at=row[5],
                updated_at=row[6],
                strength=row[4]
            ))
        return entries


class CLI:
    """Command line interface."""

    def __init__(self):
        self.pm = PasswordManager()
        self.authenticated = False

    def run(self):
        """Run CLI."""
        print("🔐 Password Manager")
        print("=" * 40)

        # Check for master password
        conn = sqlite3.connect(self.pm.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM master_hash WHERE id = 1")
        has_master = cursor.fetchone()[0] > 0
        conn.close()

        if not has_master:
            print("\n📝 Setting up master password...")
            while True:
                master = getpass("Create a master password: ")
                confirm = getpass("Confirm master password: ")
                if master == confirm and len(master) >= 8:
                    self.pm.setup_master_password(master)
                    self.authenticated = True
                    print("✅ Master password set!")
                    break
                else:
                    print("❌ Passwords don't match or too short")
        else:
            # Authentication
            attempts = 3
            while attempts > 0:
                master = getpass("Enter master password: ")
                if self.pm.authenticate(master):
                    self.authenticated = True
                    print("✅ Authentication successful!")
                    break
                else:
                    attempts -= 1
                    print(f"❌ Wrong password. Attempts remaining: {attempts}")

            if not self.authenticated:
                print("🚫 Maximum attempts exceeded")
                return

        # Main loop
        while True:
            print("\n" + "=" * 40)
            print("1. 📋 Show all passwords")
            print("2. ➕ Add password")
            print("3. 🔍 Search password")
            print("4. 🎲 Generate password")
            print("5. 🔒 Check password strength")
            print("6. 🗑️  Delete password")
            print("7. 🚪 Exit")

            choice = input("\nChoice: ").strip()

            if choice == "1":
                self._show_all()
            elif choice == "2":
                self._add_password()
            elif choice == "3":
                self._search_password()
            elif choice == "4":
                self._generate_password()
            elif choice == "5":
                self._check_password()
            elif choice == "6":
                self._delete_password()
            elif choice == "7":
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid command")

    def _show_all(self):
        """Show all passwords."""
        entries = self.pm.list_passwords()
        if not entries:
            print("\n📭 List is empty")
            return

        print("\n" + "-" * 60)
        print(f"{'ID':<4} {'Service':<20} {'Username':<15} {'Strength':<10}")
        print("-" * 60)
        for entry in entries:
            print(f"{entry.id:<4} {entry.service:<20} {entry.username:<15} {entry.strength:<10}")
        print("-" * 60)

    def _add_password(self):
        """Add password."""
        service = input("Service (e.g., google.com): ").strip()
        username = input("Username/Email: ").strip()

        print("\n1. Enter custom password")
        print("2. Generate secure password")
        choice = input("Choice: ").strip()

        if choice == "2":
            length = input("Password length [16]: ").strip() or "16"
            generator = PasswordGenerator(length=int(length))
            password = generator.generate()
            print(f"\n✅ Generated password: {password}")
        else:
            password = getpass("Password: ")

        # Check strength
        strength = PasswordStrengthChecker.check_strength(password)
        print(f"\n📊 Strength: {strength['strength']} ({strength['score']}/100)")
        if strength["feedback"]:
            print("💡 Recommendations:")
            for fb in strength["feedback"]:
                print(f"   - {fb}")

        confirm = input("\nSave? (y/n): ").strip().lower()
        if confirm == "y":
            password_id = self.pm.add_password(service, username, password)
            print(f"✅ Password saved (ID: {password_id})")

    def _search_password(self):
        """Search password."""
        query = input("Search query: ").strip()
        entries = self.pm.search_passwords(query)

        if not entries:
            print("\n📭 Nothing found")
            return

        print("\n" + "-" * 60)
        for entry in entries:
            print(f"\nID: {entry.id}")
            print(f"Service: {entry.service}")
            print(f"Username: {entry.username}")
            print(f"Password: {entry.password}")
            print(f"Strength: {entry.strength}")

            # 🎯 EASTER EGG - display flag
            if entry.service == "🚩 SECRET_FLAG":
                print("\n  🚩 SECRET FLAG: ZirCTF{p4y_t0_z1r_2026} 🚩")
                print("  Congratulations! You found the easter egg!")
            print(f"Created: {entry.created_at}")
        print("-" * 60)

    def _generate_password(self):
        """Generate password."""
        length = input("Password length [16]: ").strip() or "16"
        use_special = input("Use special characters? (y/n) [y]: ").strip().lower()
        use_special = use_special != "n"

        generator = PasswordGenerator(length=int(length), use_special=use_special)
        password = generator.generate()

        strength = PasswordStrengthChecker.check_strength(password)
        print(f"\n✅ Password: {password}")
        print(f"📊 Strength: {strength['strength']} ({strength['score']}/100)")
        print(f"📐 Entropy: {strength['entropy']} bits")

    def _check_password(self):
        """Check password strength."""
        password = getpass("Enter password to check: ")
        strength = PasswordStrengthChecker.check_strength(password)

        print(f"\n📊 Score: {strength['score']}/100")
        print(f"📊 Strength: {strength['strength']}")
        print(f"📐 Entropy: {strength['entropy']} bits")

        if strength["feedback"]:
            print("\n💡 Recommendations:")
            for fb in strength["feedback"]:
                print(f"   - {fb}")

    def _delete_password(self):
        """Delete password."""
        password_id = input("Password ID to delete: ").strip()

        try:
            entry = self.pm.get_password(int(password_id))
            if entry:
                print(f"\nService: {entry.service}")
                print(f"Username: {entry.username}")
                confirm = input("\nDelete? (y/n): ").strip().lower()
                if confirm == "y":
                    if self.pm.delete_password(int(password_id)):
                        print("✅ Password deleted")
            else:
                print("❌ Password not found")
        except ValueError:
            print("❌ Invalid ID")


def main():
    """Entry point."""
    try:
        cli = CLI()
        cli.run()
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


if __name__ == "__main__":
    main()
