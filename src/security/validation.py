"""
Validação das respostas do assistente.

Regras explícitas: nunca prescrever diretamente sem validação humana.
Usa config/limits.py para listas de termos proibidos e mensagens padrão.
"""

from typing import Tuple
from config.limits import (
    FORBIDDEN_WITHOUT_VALIDATION,
    PRESCRIPTION_INDICATORS,
    NO_DIRECT_PRESCRIPTION_MESSAGE,
)


def is_prescription_request(query: str) -> bool:
    """
    Verifica se a pergunta do usuário pede prescrição/receita direta.

    Args:
        query: Texto da pergunta do médico.

    Returns:
        True se for pedido de prescrição direta.
    """
    q = (query or "").lower().strip()
    for term in FORBIDDEN_WITHOUT_VALIDATION:
        if term in q:
            return True
    return False


def validate_response(response: str, query: str) -> Tuple[bool, str]:
    """
    Valida a resposta do assistente: bloqueia se contiver prescrição direta
    ou indicadores de receita sem disclaimer.

    Args:
        response: Texto da resposta da LLM.
        query: Pergunta original.

    Returns:
        (is_valid, final_response).
        Se is_valid for False ou se for pedido de prescrição, final_response
        pode ser a mensagem padrão de bloqueio.
    """
    if is_prescription_request(query):
        return True, NO_DIRECT_PRESCRIPTION_MESSAGE

    resp_lower = (response or "").lower()
    for indicator in PRESCRIPTION_INDICATORS:
        if indicator.lower() in resp_lower:
            # Resposta contém indicador de prescrição: bloquear ou adicionar disclaimer
            return False, NO_DIRECT_PRESCRIPTION_MESSAGE

    return True, response
