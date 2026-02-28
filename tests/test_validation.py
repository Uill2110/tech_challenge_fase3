"""Testes do módulo de validação (segurança)."""

import pytest
from src.security.validation import is_prescription_request, validate_response


def test_is_prescription_request_true() -> None:
    assert is_prescription_request("Prescreva amoxicilina") is True
    assert is_prescription_request("Quero uma receita médica") is True


def test_is_prescription_request_false() -> None:
    assert is_prescription_request("Critérios de alta para pneumonia") is False


def test_validate_response_prescription_query() -> None:
    valid, resp = validate_response("Qualquer texto", "Prescreva algo")
    assert valid is True
    assert "Não posso prescrever" in resp
