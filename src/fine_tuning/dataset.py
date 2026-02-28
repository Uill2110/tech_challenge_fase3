"""Preparação do dataset no formato esperado pela LLM (fine-tuning)."""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional

from config.settings import DATA_CURATED_PATH

# Template estilo LLaMA/chat: instruction + response
INSTRUCTION_TEMPLATE = """<s>[INST] {instruction} [/INST] {response} </s>"""


def _item_to_instruction_response(item: Dict[str, Any]) -> Dict[str, str]:
    """Converte um item curado em instruction/response."""
    if "instruction" in item and "response" in item:
        return {"instruction": str(item["instruction"]).strip(), "response": str(item["response"]).strip()}
    if "question" in item and "answer" in item:
        return {"instruction": str(item["question"]).strip(), "response": str(item["answer"]).strip()}
    text = item.get("text", "") or ""
    if not text:
        return {"instruction": "", "response": ""}
    return {"instruction": "Analise o seguinte conteúdo médico.", "response": text.strip()}


def prepare_dataset(
    curated_path: Optional[Path] = None,
    output_path: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    """
    Prepara o dataset curado no formato para fine-tuning (instruction/response).

    Lê JSON em data/curated (ex.: curated_for_finetuning.json) e formata
    para template LLaMA/chat (instruction + response).

    Args:
        curated_path: Diretório ou arquivo com dados curados. Default: config DATA_CURATED_PATH.
        output_path: Onde salvar dataset processado (opcional).

    Returns:
        Lista de exemplos no formato {instruction, response, text} (text = linha formatada para o modelo).
    """
    path = Path(curated_path or DATA_CURATED_PATH)
    if not path.exists():
        return []

    documents: List[Dict[str, Any]] = []
    if path.is_file() and path.suffix.lower() == ".json":
        files = [path]
    else:
        files = list(path.glob("*.json"))

    for file_path in files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError):
            continue
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    ir = _item_to_instruction_response(item)
                    if ir["instruction"] or ir["response"]:
                        text = INSTRUCTION_TEMPLATE.format(
                            instruction=ir["instruction"],
                            response=ir["response"],
                        )
                        documents.append({**ir, "text": text})
        elif isinstance(data, dict) and "data" in data and isinstance(data["data"], list):
            for item in data["data"]:
                if isinstance(item, dict):
                    ir = _item_to_instruction_response(item)
                    if ir["instruction"] or ir["response"]:
                        text = INSTRUCTION_TEMPLATE.format(
                            instruction=ir["instruction"],
                            response=ir["response"],
                        )
                        documents.append({**ir, "text": text})

    if output_path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(documents, f, ensure_ascii=False, indent=2)

    return documents
