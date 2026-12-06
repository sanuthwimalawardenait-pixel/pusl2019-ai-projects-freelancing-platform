"""Create an administrator using a password hash, never a plaintext SQL value."""
import getpass
import os

import mysql.connector
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

load_dotenv()


def main():
    name = input("Administrator name: ").strip()
    email = input("Administrator email: ").strip().lower()
    password = getpass.getpass("Choose administrator password: ")
    if not name or not email or len(password) < 12:
        raise SystemExit("Name and email are required; use a password of at least 12 characters.")
    if password != getpass.getpass("Confirm password: "):
        raise SystemExit("Passwords did not match.")
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "ai_freelance_platform"),
    )
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO `admin` (full_name, email, password_hash, admin_role) "
            "VALUES (%s, %s, %s, %s)",
            (name, email, generate_password_hash(password), "Platform Admin"),
        )
        conn.commit()
        print("Active administrator created.")
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()
