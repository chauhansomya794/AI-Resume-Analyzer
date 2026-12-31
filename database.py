import sqlite3
import hashlib
import os

DB_NAME = "resume_history.db"


# Password Security
def hash_password(password):

    salt = os.urandom(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        200000
    )

    return salt.hex() + "$" + hashed.hex()


def verify_password(password, stored):

    try:

        salt, original_hash = stored.split("$")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            bytes.fromhex(salt),
            200000
        )

        return new_hash.hex() == original_hash

    except Exception:
        return False


# Create Database
# ==============================
# CREATE DATABASE
# ==============================

def create_database():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    # History Table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            job_role TEXT,
            resume_score INTEGER,
            ats_score INTEGER,
            summary TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # User Table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Add username column to existing history table

    columns = [
        row[1] for row in
        cursor.execute("PRAGMA table_info(history)").fetchall()
    ]

    if "username" not in columns:

        cursor.execute(
            "ALTER TABLE history ADD COLUMN username TEXT"
        )

    # Add email column to existing users table

    user_columns = [
        row[1] for row in
        cursor.execute("PRAGMA table_info(users)").fetchall()
    ]

    if "email" not in user_columns:

        cursor.execute(
            "ALTER TABLE users ADD COLUMN email TEXT"
        )

    # STEP 2: Password Reset OTP Table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS password_reset (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            otp_hash TEXT NOT NULL,
            expiry REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()

    conn.close()

# ==============================
# USER SIGNUP
# ==============================

def signup_user(username, password, email=""):

    username = username.strip()
    email = email.strip().lower()

    if len(username) < 3:

        return False, "Username must contain at least 3 characters."

    if len(password) < 8:

        return False, "Password must contain at least 8 characters."

    if not email or "@" not in email or "." not in email:

        return False, "Please enter a valid email address."

    conn = sqlite3.connect(DB_NAME)

    try:

        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO users (username, password, email)
            VALUES (?, ?, ?)
            """,
            (
                username,
                hash_password(password),
                email
            )
        )

        conn.commit()

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:

        return False, "Username already exists."

    finally:

        conn.close()


# User Login
def login_user(username, password):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        "SELECT password FROM users WHERE username = ?",
        (username.strip(),)
    )

    user = cursor.fetchone()

    conn.close()

    if user and verify_password(password, user[0]):

        return True, "Login successful!"

    return False, "Invalid username or password."


# Save Resume Analysis
def save_analysis(result, username=None):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO history
        (name, job_role, resume_score, ats_score, summary, username)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        result.get("name", username or ""),
        result["job_role"],
        result["resume_score"],
        result["ats_score"],
        result["summary"],
        username
    ))

    conn.commit()

    conn.close()


# Get Analysis History
def get_history(username=None):

    conn = sqlite3.connect(DB_NAME)

    conn.row_factory = sqlite3.Row

    if username:

        rows = conn.execute(
            "SELECT * FROM history WHERE username = ? ORDER BY id DESC",
            (username,)
        ).fetchall()

    else:

        rows = conn.execute(
            "SELECT * FROM history ORDER BY id DESC"
        ).fetchall()

    conn.close()

    return [dict(row) for row in rows]


# Delete History
# Delete History Securely
def delete_history(history_id, username):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM history
        WHERE id = ? AND username = ?
        """,
        (history_id, username)
    )

    conn.commit()

    deleted = cursor.rowcount

    conn.close()

    return deleted
# Change User Password

def change_password(username, old_password, new_password):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        "SELECT password FROM users WHERE username = ?",
        (username,)
    )

    user = cursor.fetchone()

    if not user:
        conn.close()
        return False, "User not found."

    if not verify_password(old_password, user[0]):
        conn.close()
        return False, "Old password is incorrect."

    if len(new_password) < 8:
        conn.close()
        return False, "Password must contain at least 8 characters."

    new_hashed_password = hash_password(new_password)

    cursor.execute(
        "UPDATE users SET password = ? WHERE username = ?",
        (new_hashed_password, username)
    )

    conn.commit()
    conn.close()

    return True, "Password changed successfully!"
# ==============================
# FORGOT PASSWORD FUNCTIONS
# ==============================

import time
import secrets


# Generate OTP

def generate_otp():

    return str(secrets.randbelow(900000) + 100000)


# Save OTP

def save_reset_otp(username, otp):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    otp_hash = hash_password(otp)

    expiry = time.time() + 300

    cursor.execute(
        "DELETE FROM password_reset WHERE username = ?",
        (username,)
    )

    cursor.execute(
        """
        INSERT INTO password_reset
        (username, otp_hash, expiry)
        VALUES (?, ?, ?)
        """,
        (username, otp_hash, expiry)
    )

    conn.commit()

    conn.close()


# Verify OTP

def verify_reset_otp(username, otp):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, otp_hash, expiry
        FROM password_reset
        WHERE username = ?
        ORDER BY id DESC LIMIT 1
        """,
        (username,)
    )

    record = cursor.fetchone()

    if not record:

        conn.close()
        return False

    otp_id, stored_hash, expiry = record

    if time.time() > expiry:

        cursor.execute(
            "DELETE FROM password_reset WHERE id = ?",
            (otp_id,)
        )

        conn.commit()
        conn.close()

        return False

    if verify_password(otp, stored_hash):

        conn.close()
        return True

    conn.close()

    return False


# Reset Password

def reset_user_password(username, new_password):

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE username = ?",
        (username,)
    )

    user = cursor.fetchone()

    if not user:

        conn.close()
        return False, "User not found."

    if len(new_password) < 8:

        conn.close()
        return False, "Password must contain at least 8 characters."

    new_hash = hash_password(new_password)

    cursor.execute(
        """
        UPDATE users
        SET password = ?
        WHERE username = ?
        """,
        (new_hash, username)
    )

    cursor.execute(
        "DELETE FROM password_reset WHERE username = ?",
        (username,)
    )

    conn.commit()

    conn.close()

    return True, "Password reset successfully!"
def get_username_by_email(email):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT username FROM users WHERE LOWER(email) = LOWER(?)",
        (email.strip(),)
    )

    result = cursor.fetchone()

    conn.close()

    if result:
        return result[0]

    return None