"""Avaliação do modelo fine-tunado (para relatório técnico)."""

import json
from pathlib import Path
from typing import Optional, Dict, Any

from config.settings import MODEL_PATH, DATA_CURATED_PATH


def evaluate_model(
    model_path: Optional[Path] = None,
    eval_dataset_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Avalia o modelo em métricas (loss/perplexity em dataset de avaliação).

    Args:
        model_path: Caminho do modelo fine-tunado.
        eval_dataset_path: Caminho do dataset de avaliação (JSON com lista de {text} ou {instruction, response}).

    Returns:
        Dicionário com métricas (eval_loss, perplexity) para relatório.
    """
    model_path = Path(model_path or MODEL_PATH)
    eval_path = Path(eval_dataset_path or DATA_CURATED_PATH)
    if not model_path.exists():
        return {"error": "model_path não encontrado", "eval_loss": None, "perplexity": None}
    if eval_path.is_dir():
        eval_files = list(eval_path.glob("*.json"))
        eval_path = eval_files[0] if eval_files else None
    if not eval_path or not Path(eval_path).exists():
        return {"error": "eval_dataset não encontrado", "eval_loss": None, "perplexity": None}

    try:
        from transformers import AutoTokenizer, AutoModelForCausalLM
        from torch.nn import CrossEntropyLoss
        import torch
    except ImportError:
        return {"error": "transformers/torch não instalados", "eval_loss": None, "perplexity": None}

    try:
        with open(eval_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return {"error": "falha ao ler dataset", "eval_loss": None, "perplexity": None}

    items = data if isinstance(data, list) else data.get("data", [])
    texts = []
    for item in items:
        if isinstance(item, dict):
            texts.append(item.get("text", item.get("response", "")) or "")
    if not texts:
        return {"eval_loss": None, "perplexity": None, "num_samples": 0}

    tokenizer = AutoTokenizer.from_pretrained(str(model_path), trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(str(model_path), trust_remote_code=True, torch_dtype="auto")
    model.eval()

    loss_fn = CrossEntropyLoss(reduction="mean")
    total_loss = 0.0
    n = 0
    max_length = 256
    for text in texts[: min(len(texts), 50)]:
        enc = tokenizer(text, return_tensors="pt", truncation=True, max_length=max_length)
        with torch.no_grad():
            out = model(**enc, labels=enc["input_ids"])
            total_loss += out.loss.item()
            n += 1
    eval_loss = total_loss / n if n else None
    import math
    perplexity = math.exp(eval_loss) if eval_loss is not None else None
    return {"eval_loss": eval_loss, "perplexity": perplexity, "num_samples": n}
