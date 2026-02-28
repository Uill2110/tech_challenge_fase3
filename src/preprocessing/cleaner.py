"""Limpeza e normalização de texto para preprocessing."""

import re
import unicodedata
from typing import Optional


def clean_text(text: str, lowercase: bool = False) -> str:
    """
    Aplica técnicas de preprocessing ao texto (normalização, remoção de ruído).

    Args:
        text: Texto bruto.
        lowercase: Se True, normaliza para minúsculas (opcional para dados médicos).

    Returns:
        Texto limpo.
    """
    if not text or not isinstance(text, str):
        return ""
    t = text.strip()
    if not t:
        return ""
    # Normalização Unicode (NFC)
    t = unicodedata.normalize("NFC", t)
    # Colapsar múltiplos espaços/newlines em um único espaço
    t = re.sub(r"\s+", " ", t)
    t = t.strip()
    if lowercase:
        t = t.lower()
    return t
