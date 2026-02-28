"""
Script para executar o fine-tuning da LLM com os dados curados.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config.settings import BASE_MODEL_NAME, MODEL_PATH, DATA_CURATED_PATH
from src.fine_tuning.dataset import prepare_dataset
from src.fine_tuning.train import run_training


def main() -> None:
    dataset = prepare_dataset()
    if not dataset:
        print("No curated data found. Add data to data/curated and run preprocessing first.")
        return
    output_dir = run_training(
        base_model=BASE_MODEL_NAME,
        output_dir=Path(MODEL_PATH),
    )
    print(f"Training complete. Model saved to: {output_dir}")


if __name__ == "__main__":
    main()
