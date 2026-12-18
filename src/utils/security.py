import bcrypt

def hash_password(password: str) -> str:
    """Hash a plain-text password for storage."""
    # 1. Convert string to bytes
    password_bytes = password.encode("utf-8")
    # 2. Generate a random salt and hash
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    # 3. Store as a string in SQLite
    return hashed.decode("utf-8")

def verify_password(password: str, hashed_password: str) -> bool:
    """Check if a plain-text password matches the stored hash."""
    try:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            hashed_password.encode("utf-8")
        )
    except ValueError:
        # Invalid hash format
        return False