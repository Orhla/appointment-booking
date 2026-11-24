import pytest
from app.lib.utils import normalise_email


def test_lowercases_email():
    assert normalise_email("User@Example.COM") == "user@example.com"

def test_strips_surrounding_whitespace():
    assert normalise_email("\t\n   User@Example.COM \r\n") == "user@example.com"

def test_already_normalized_email_is_unchanged():
    assert normalise_email("user@example.com") == "user@example.com"

def test_is_idempotent():
    once = normalise_email("  User@Example.COM  ")
    twice = normalise_email(once)
    assert once == twice == "user@example.com"