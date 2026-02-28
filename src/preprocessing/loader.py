"""Carregamento de dados brutos (protocolos, FAQ, laudos)."""

import json
from pathlib import Path
from typing import List, Dict, Any

from config.settings import DATA_RAW_PATH


def _normalize_document(item: Dict[str, Any], source_file: str) -> Dict[str, Any]:
    """
    Normaliza um item para o formato padrão com chave "text".
    Aceita: {"text": "..."}, {"question": "...", "answer": "..."}, {"content": "..."}.
    """
    if "text" in item and item["text"]:
        text = item["text"] if isinstance(item["text"], str) else str(item["text"])
    elif "question" in item or "answer" in item:
        q = item.get("question", "") or ""
        a = item.get("answer", "") or ""
        text = f"{q}\n{a}" if isinstance(q, str) and isinstance(a, str) else str(item)
    elif "content" in item and item["content"]:
        text = item["content"] if isinstance(item["content"], str) else str(item["content"])
    else:
        text = json.dumps(item, ensure_ascii=False)
    return {"text": text.strip(), "source": source_file, **{k: v for k, v in item.items() if k not in ("text", "question", "answer", "content")}}


def _load_json_file(file_path: Path, source_label: str) -> List[Dict[str, Any]]:
    """Carrega um arquivo JSON (array ou objeto com lista) e retorna lista de documentos."""
    documents: List[Dict[str, Any]] = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        raise ValueError(f"Erro ao ler JSON {file_path}: {e}") from e

    if isinstance(data, list):
        for i, item in enumerate(data):
            if isinstance(item, dict):
                documents.append(_normalize_document(item, source_label))
            elif isinstance(item, str):
                documents.append({"text": item, "source": source_label})
    elif isinstance(data, dict):
        # Objeto com uma chave que é lista (ex.: "data", "documents", "items")
        for key in ("data", "documents", "items", "records", "results"):
            if key in data and isinstance(data[key], list):
                for item in data[key]:
                    if isinstance(item, dict):
                        documents.append(_normalize_document(item, source_label))
                    elif isinstance(item, str):
                        documents.append({"text": item, "source": source_label})
                break
        if not documents:
            documents.append(_normalize_document(data, source_label))
    return documents


def load_raw_data(source: str = "all") -> List[Dict[str, Any]]:
    """
    Carrega dados brutos do diretório data/raw.
    Suporta arquivos JSON (array ou objeto com lista em "data"/"documents"/"items").

    Args:
        source: "protocols" | "faq" | "laudos" | "all" (filtra por prefixo do nome do arquivo).

    Returns:
        Lista de documentos (dict com "text" e metadados).
    """
    raw_path = Path(DATA_RAW_PATH)
    if not raw_path.exists():
        return []

    documents: List[Dict[str, Any]] = []
    source_map = {"protocols": "protocols", "faq": "faq", "laudos": "laudos"}

    for json_path in sorted(raw_path.glob("*.json")):
        name = json_path.stem.lower()
        if source != "all":
            expected = source_map.get(source, source)
            if expected not in name and name != expected:
                continue
        try:
            docs = _load_json_file(json_path, json_path.name)
            documents.extend(docs)
        except ValueError:
            raise

    return documents
