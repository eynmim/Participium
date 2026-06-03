from __future__ import annotations

import pytest

from participium.core.exceptions import (
    AuthenticationError,
    AuthorizationError,
    DomainError,
    NotFoundError,
    ValidationError,
)


pytestmark = pytest.mark.unit


# ---------------------------------------------------------------------------
# Default status codes per subclass.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "exception_class, expected_status_code",
    [
        (DomainError, 400),
        (ValidationError, 400),
        (AuthenticationError, 401),
        (AuthorizationError, 403),
        (NotFoundError, 404),
    ],
)
def test_default_status_code_matches_class_attribute(exception_class, expected_status_code):
    error = exception_class()
    assert error.status_code == expected_status_code


# ---------------------------------------------------------------------------
# Inheritance.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "subclass",
    [ValidationError, AuthenticationError, AuthorizationError, NotFoundError],
)
def test_subclasses_inherit_from_domain_error(subclass):
    assert issubclass(subclass, DomainError)
    assert issubclass(subclass, Exception)


def test_domain_error_inherits_from_exception():
    assert issubclass(DomainError, Exception)


# ---------------------------------------------------------------------------
# Message handling.
# ---------------------------------------------------------------------------

def test_message_is_preserved_on_str_conversion():
    error = ValidationError("Username already in use.")
    assert str(error) == "Username already in use."


def test_message_defaults_to_empty_string():
    error = ValidationError()
    assert str(error) == ""


# ---------------------------------------------------------------------------
# status_code override via constructor.
# ---------------------------------------------------------------------------

def test_constructor_status_code_overrides_class_default():
    error = DomainError("Conflict.", status_code=409)
    assert error.status_code == 409


def test_constructor_status_code_override_on_subclass():
    error = NotFoundError("Gone.", status_code=410)
    assert error.status_code == 410


def test_default_class_attribute_is_unchanged_after_instance_override():
    # Overriding on one instance must not mutate the class default for new
    # instances created afterwards.
    error_with_override = ValidationError("x", status_code=422)
    fresh_error = ValidationError("y")

    assert error_with_override.status_code == 422
    assert fresh_error.status_code == 400


# ---------------------------------------------------------------------------
# Raise / catch behavior.
# ---------------------------------------------------------------------------

def test_validation_error_can_be_caught_as_domain_error():
    with pytest.raises(DomainError) as exc_info:
        raise ValidationError("bad input")
    assert isinstance(exc_info.value, ValidationError)


def test_not_found_error_can_be_caught_as_domain_error():
    with pytest.raises(DomainError):
        raise NotFoundError("missing")


def test_subclasses_do_not_catch_each_other():
    # NotFoundError must not be caught as ValidationError and vice versa.
    with pytest.raises(NotFoundError):
        try:
            raise NotFoundError("missing")
        except ValidationError:
            pytest.fail("NotFoundError should not be caught as ValidationError")
