"""Explainability: indicar fonte da informação utilizada na resposta."""

from typing import List, Optional, Dict, Any


def add_sources_to_response(
    response: str,
    sources: Optional[List[Dict[str, Any]]] = None,
) -> str:
    """
    Anexa à resposta as fontes da informação (protocolo, documento, trecho).

    Args:
        response: Texto da resposta da LLM.
        sources: Lista de {title, snippet, path} ou similar.

    Returns:
        Resposta com seção "Fontes:" ou equivalente.
    """
    if not sources:
        return response
    lines = [response.strip(), "", "Fontes:"]
    for s in sources:
        title = s.get("title", "Documento")
        snippet = s.get("snippet", "")
        lines.append(f"- {title}: {snippet}")
    return "\n".join(lines)
