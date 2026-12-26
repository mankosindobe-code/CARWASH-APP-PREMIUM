
import hashlib
import hmac
import os
import secrets


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600_000,
    )

    return salt.hex() + ":" + password_hash.hex()


def verify_password(password, stored_hash):
    try:
        salt_hex, hash_hex = stored_hash.split(":")
        salt = bytes.fromhex(salt_hex)

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            600_000,
        )

        return hmac.compare_digest(
            calculated_hash.hex(),
            hash_hex,
        )

    except (ValueError, TypeError):
        return False


def create_user(email, password, role):
    if role not in ("boss", "staff"):
        raise ValueError("Invalid user role.")

    if not email or not email.strip():
        raise ValueError("Email is required.")

    if len(password) < 8:
        raise ValueError("Password must contain at least 8 characters.")

    return {
        "email": email.strip().lower(),
        "password_hash": hash_password(password),
        "role": role,
        "active": True,
    }


def authenticate_user(email, password, users):
    email = email.strip().lower()

    for user in users:
        if (
            user.get("email") == email
            and user.get("active", True)
            and verify_password(
                password,
                user.get("password_hash", ""),
            )
        ):
            return {
                "email": user["email"],
                "role": user["role"],
            }

    return None
