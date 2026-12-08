from app.core.security import (
    generate_session_token,
    hash_session_token,
)


def test_session_tokens_are_unique() -> None:
    first = generate_session_token()
    second = generate_session_token()

    assert first != second


def test_session_token_is_not_stored_as_its_hash() -> None:
    token = generate_session_token()
    token_hash = hash_session_token(token)

    assert token_hash != token
    assert len(token_hash) == 64


def test_session_token_hash_is_deterministic() -> None:
    token = generate_session_token()

    assert hash_session_token(token) == hash_session_token(token)


def test_different_tokens_have_different_hashes() -> None:
    first = generate_session_token()
    second = generate_session_token()

    assert hash_session_token(first) != hash_session_token(second)
