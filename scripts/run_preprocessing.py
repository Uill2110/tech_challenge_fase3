"""
Script para executar o pipeline de preprocessing: carregar dados brutos,
limpar, anonimizar e salvar em data/processed e data/curated.
"""

import json
import sys
from pathlib import Path

# Garante que o root do projeto está no path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config.settings import DATA_RAW_PATH, DATA_PROCESSED_PATH, DATA_CURATED_PATH
from src.preprocessing.loader import load_raw_data
from src.preprocessing.cleaner import clean_text
from src.preprocessing.anonymizer import anonymize_text


def main() -> None:
    raw = load_raw_data("all")
    processed = []
    for doc in raw:
        text = doc.get("text", "")
        text = clean_text(text)
        text = anonymize_text(text)
        processed.append({**doc, "text": text})

    processed_path = Path(DATA_PROCESSED_PATH)
    curated_path = Path(DATA_CURATED_PATH)
    processed_path.mkdir(parents=True, exist_ok=True)
    curated_path.mkdir(parents=True, exist_ok=True)

    out_processed = processed_path / "processed_documents.json"
    with open(out_processed, "w", encoding="utf-8") as f:
        json.dump(processed, f, ensure_ascii=False, indent=2)

    out_curated = curated_path / "curated_for_finetuning.json"
    curated = [{"text": d.get("text", ""), "source": d.get("source", "")} for d in processed if d.get("text")]
    with open(out_curated, "w", encoding="utf-8") as f:
        json.dump(curated, f, ensure_ascii=False, indent=2)

    # Gera patient_records.json para o fluxo clínico (assistant/flow demo)
    patient_records_path = processed_path / "patient_records.json"
    if not patient_records_path.exists():
        sample_records = {
            "P001": {
                "patient_id": "P001",
                "exams_pending": ["Hemograma", "Glicemia de jejum", "Raio-X de tórax"],
                "history": ["Alta recente por pneumonia", "Acompanhamento pós-alta"],
            },
            "P002": {
                "patient_id": "P002",
                "exams_pending": [],
                "history": ["Controle de hipertensão"],
            },
        }
        with open(patient_records_path, "w", encoding="utf-8") as f:
            json.dump(sample_records, f, ensure_ascii=False, indent=2)
        print(f"Sample patient_records.json created at {patient_records_path}.")

    print(f"Processed {len(processed)} documents. Saved to {out_processed} and {out_curated}.")

if __name__ == "__main__":
    main()
