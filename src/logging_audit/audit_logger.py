"""Logger de auditoria para rastreamento de consultas e respostas do assistente."""

import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Any

from config.settings import LOG_DIR


def get_audit_logger(name: str = "assistant_audit", log_dir: Optional[Path] = None) -> logging.Logger:
    """
    Retorna um logger configurado para auditoria (arquivo + opcional console).

    Args:
        name: Nome do logger.
        log_dir: Diretório dos logs. Default: config LOG_DIR.

    Returns:
        Logger configurado.
    """
    log_path = log_dir or Path(LOG_DIR)
    log_path.mkdir(parents=True, exist_ok=True)
    log_file = log_path / "audit.log"

    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    fh.setFormatter(formatter)
    logger.addHandler(fh)
    return logger


def log_query(logger: logging.Logger, query: str, patient_id: Optional[str] = None, extra: Optional[dict] = None) -> None:
    """Registra uma consulta ao assistente."""
    logger.info(
        "QUERY | patient_id=%s | query=%s",
        patient_id or "N/A",
        query[:200] + "..." if len(query) > 200 else query,
        extra=extra,
    )


def log_response(logger: logging.Logger, response: str, validated: bool, extra: Optional[dict] = None) -> None:
    """Registra a resposta e se foi validada (segurança)."""
    logger.info(
        "RESPONSE | validated=%s | length=%d",
        validated,
        len(response or ""),
        extra=extra,
    )
