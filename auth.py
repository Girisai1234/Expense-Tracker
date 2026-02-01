import sqlite3
import re
from werkzeug.security import generate_password_hash, check_password_hash


def is_valid_username(username):
    return len(username) >= 8


def is_valid_password(password):
    # At least 8 chars, starts with capital, contains number
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"

    if not password[0].isupper():
        return False, "Password must start with a capital letter"

    if not any(char.isdigit() for char in password):
        return False, "Password must contain at least one number"

    return True, None


def register_user(username, password):
    # Username validation
    if not is_valid_username(username):
        return False, "Username must be at least 8 characters long"

    # Password validation
    valid, error = is_valid_password(password)
    if not valid:
        return False, error

    conn = sqlite3.connect("expenses.db")
    c = conn.cursor()

    try:
        hashed_password = generate_password_hash(password)

        c.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed_password)
        )
        conn.commit()
        return True, None

    except sqlite3.IntegrityError:
        return False, "Username already exists!"

    finally:
        conn.close()


def validate_user(username, password):
    conn = sqlite3.connect("expenses.db")
    c = conn.cursor()

    c.execute(
        "SELECT password FROM users WHERE username = ?",
        (username,)
    )
    result = c.fetchone()
    conn.close()

    if result:
        return check_password_hash(result[0], password)

    return False


