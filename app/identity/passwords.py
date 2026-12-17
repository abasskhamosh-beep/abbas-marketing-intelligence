"""Argon2id password hashing and verification."""
from functools import lru_cache
from pwdlib import PasswordHash, exceptions
_password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return _password_hash.hash(password)

def verify_password(password: str, encoded_hash: str) -> bool:
    try:
        return _password_hash.verify(password, encoded_hash)
    except exceptions.UnknownHashError:
        return False

@lru_cache(maxsize=1)
def dummy_password_hash() -> str:
    return _password_hash.hash("dummy-password-for-nonexistent-account")
