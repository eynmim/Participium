from __future__ import annotations

from participium.core.security import verify_password

import pytest

# Fixture placeholder:
# when the real implementation is available, this value must be replaced with a real stored hash corresponding to "CorrectPassword123".
HASH_FOR_CORRECT_PASSWORD = "HASH_FOR_CorrectPassword123"
MALFORMED_HASH = "NOT_A_VALID_HASH_FORMAT"


@pytest.mark.skip(reason="Disabled.")
def test_verify_password_success_match() -> None:
    result = verify_password("CorrectPassword123", HASH_FOR_CORRECT_PASSWORD)
    assert result is True


@pytest.mark.skip(reason="Disabled.")
def test_verify_password_wrong_password() -> None:
    result = verify_password("WrongPassword123", HASH_FOR_CORRECT_PASSWORD)
    assert result is False


@pytest.mark.skip(reason="Disabled.")
def test_verify_password_empty_password() -> None:
    result = verify_password("", HASH_FOR_CORRECT_PASSWORD)
    assert result is False


@pytest.mark.skip(reason="Disabled.")
def test_verify_password_empty_hash() -> None:
    result = verify_password("CorrectPassword123", "")
    assert result is False


@pytest.mark.skip(reason="Disabled.")
def test_verify_password_both_empty() -> None:
    result = verify_password("", "")
    assert result is False


@pytest.mark.skip(reason="Disabled.")
def test_verify_password_case_sensitive_mismatch() -> None:
    result = verify_password("correctpassword123", HASH_FOR_CORRECT_PASSWORD)
    assert result is False


@pytest.mark.skip(reason="Disabled.")
def test_verify_password_malformed_hash() -> None:
    result = verify_password("CorrectPassword123", MALFORMED_HASH)
    assert result is False