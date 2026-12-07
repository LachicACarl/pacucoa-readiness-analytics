from pwdlib import PasswordHash

from app.core.security import hash_password, verify_password


def test_password_hash_round_trip() -> None:
    password = "correct horse battery staple 2026"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("incorrect password", hashed)


def test_password_hash_rejects_short_password() -> None:
    import pytest

    with pytest.raises(ValueError, match="at least 12 characters"):
        hash_password("too-short")


def test_hash_uses_argon2() -> None:
    password = "correct horse battery staple"
    hashed = hash_password(password)
    assert hashed.startswith("$argon2")
