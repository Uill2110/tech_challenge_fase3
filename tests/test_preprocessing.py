"""Testes do módulo de preprocessing."""

import pytest
from src.preprocessing.cleaner import clean_text
from src.preprocessing.anonymizer import anonymize_text


def test_clean_text_empty() -> None:
    assert clean_text("") == ""
    assert clean_text("   ") == ""


def test_clean_text_strip() -> None:
    assert clean_text("  hello  ") == "hello"


def test_anonymize_text_empty() -> None:
    assert anonymize_text("") == ""
