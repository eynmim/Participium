import pytest

from participium.core.security import generate_token, hash_password, verify_password


pytestmark = pytest.mark.unit


def test_hash_password_does_not_store_plain_password():
    password = "Secret123!"
    hashed = hash_password(password)

    assert hashed != password
    assert isinstance(hashed, str)


def test_verify_password_accepts_correct_password():
    password = "Secret123!"
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_verify_password_rejects_wrong_password():
    hashed = hash_password("Secret123!")

    assert verify_password("Wrong123!", hashed) is False


def test_generate_token_returns_unique_strings():
    token1 = generate_token()
    token2 = generate_token()

    assert isinstance(token1, str)
    assert isinstance(token2, str)
    assert token1 != token2