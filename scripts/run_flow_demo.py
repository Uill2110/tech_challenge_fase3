"""
Script para demonstrar o fluxo automatizado LangGraph (paciente -> exames/alertas/sugestões).
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.flows.clinical_flow import build_clinical_flow, run_flow


def main() -> None:
    flow = build_clinical_flow()
    patient_info = {"id": "P001", "context": "Paciente em acompanhamento pós-alta."}
    result = run_flow(flow, patient_info)
    print("Resultado do fluxo:", result)


if __name__ == "__main__":
    main()
