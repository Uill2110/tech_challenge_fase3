"""Ferramentas do assistente (ex.: consulta a prontuários e registros)."""

import json
from pathlib import Path
from typing import Optional, Dict, Any

from config.settings import DATA_PROCESSED_PATH


def _load_patient_records() -> Dict[str, Dict[str, Any]]:
    """Carrega prontuários de data/processed/patient_records.json se existir."""
    path = Path(DATA_PROCESSED_PATH) / "patient_records.json"
    if not path.exists():
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}
    if isinstance(data, dict):
        return data
    if isinstance(data, list):
        return {str(item.get("patient_id", i)): item for i, item in enumerate(data) if isinstance(item, dict)}
    return {}


def get_patient_record(patient_id: str) -> Dict[str, Any]:
    """
    Consulta prontuário/registros do paciente em base estruturada.

    Lê de data/processed/patient_records.json (chave por patient_id) ou retorna
    registro vazio. Formato esperado: {"P001": {"exams_pending": [...], "history": [...]}}.

    Args:
        patient_id: Identificador do paciente (anonimizado).

    Returns:
        Dicionário com dados do prontuário (ex.: exames pendentes, histórico).
    """
    records = _load_patient_records()
    out = records.get(patient_id, {"patient_id": patient_id, "exams_pending": [], "history": []})
    if "patient_id" not in out:
        out["patient_id"] = patient_id
    if "exams_pending" not in out:
        out["exams_pending"] = []
    if "history" not in out:
        out["history"] = []
    return out


def get_pending_exams(patient_id: str) -> list:
    """Retorna lista de exames pendentes para o paciente."""
    record = get_patient_record(patient_id)
    return record.get("exams_pending", [])
