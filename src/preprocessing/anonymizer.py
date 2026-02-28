"""Anonimização de dados médicos (LGPD/compliance)."""

import re
from typing import Optional


# CPF: XXX.XXX.XXX-XX ou 11 dígitos consecutivos
_CPF_PATTERN = re.compile(
    r"\b(\d{3}\.\d{3}\.\d{3}-\d{2}|\d{11})\b"
)
# Datas: DD/MM/YYYY, DD-MM-YYYY, YYYY-MM-DD
_DATE_PATTERN = re.compile(
    r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}[/-]\d{1,2}[/-]\d{1,2})\b"
)
# Números de prontuário comuns: 6-10 dígitos isolados (evitar substituir números clínicos)
# Apenas sequências que parecem documento (ex.: "Prontuário 12345678")
_PATIENT_ID_PATTERN = re.compile(
    r"\b(prontu[aá]rio|registro|id)\s*[#:]?\s*(\d{6,10})\b",
    re.IGNORECASE
)


def anonymize_text(text: str) -> str:
    """
    Anonimiza dados sensíveis no texto (CPF, datas, referências a prontuário).

    Args:
        text: Texto com possíveis dados pessoais.

    Returns:
        Texto anonimizado.
    """
    if not text or not isinstance(text, str):
        return ""
    out = text
    out = _CPF_PATTERN.sub("[CPF]", out)
    out = _DATE_PATTERN.sub("[DATA]", out)
    out = _PATIENT_ID_PATTERN.sub(r"\1 [ID_ANONIMIZADO]", out)
    return out
