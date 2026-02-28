"""Configurações centralizadas do projeto."""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(os.getenv("PROJECT_ROOT", ".")).resolve()
DATA_RAW_PATH = Path(os.getenv("DATA_RAW_PATH", PROJECT_ROOT / "data" / "raw")).resolve()
DATA_PROCESSED_PATH = Path(os.getenv("DATA_PROCESSED_PATH", PROJECT_ROOT / "data" / "processed")).resolve()
DATA_CURATED_PATH = Path(os.getenv("DATA_CURATED_PATH", PROJECT_ROOT / "data" / "curated")).resolve()
MODEL_PATH = Path(os.getenv("MODEL_PATH", PROJECT_ROOT / "models")).resolve()
LOG_DIR = Path(os.getenv("LOG_DIR", PROJECT_ROOT / "logs")).resolve()

BASE_MODEL_NAME = os.getenv("BASE_MODEL_NAME", "meta-llama/Llama-2-7b-hf")


def get_settings():
    """Retorna um dicionário com as configurações atuais."""
    return {
        "project_root": str(PROJECT_ROOT),
        "data_raw_path": str(DATA_RAW_PATH),
        "data_processed_path": str(DATA_PROCESSED_PATH),
        "data_curated_path": str(DATA_CURATED_PATH),
        "model_path": str(MODEL_PATH),
        "log_dir": str(LOG_DIR),
        "base_model_name": BASE_MODEL_NAME,
    }
