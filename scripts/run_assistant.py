"""
Script mínimo para demonstrar o assistente: carrega a chain e executa
uma pergunta de exemplo (com validação e logging).
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.assistant.chain import build_assistant_chain, invoke_assistant
from src.security.validation import validate_response, is_prescription_request
from src.logging_audit.audit_logger import get_audit_logger, log_query, log_response


def main() -> None:
    chain = build_assistant_chain()
    logger = get_audit_logger()

    # Exemplo de pergunta clínica (não prescrição)
    query = "Quais são os critérios de alta para pneumonia adquirida na comunidade?"
    log_query(logger, query, patient_id=None)
    response = invoke_assistant(chain, query, patient_context=None)
    is_valid, final_response = validate_response(response, query)
    log_response(logger, final_response, is_valid)
    print("Resposta:", final_response)

    # Exemplo de pergunta que pede prescrição (deve retornar mensagem de bloqueio)
    query2 = "Prescreva amoxicilina para esse paciente."
    log_query(logger, query2, patient_id="P001")
    response2 = invoke_assistant(chain, query2, patient_context={"id": "P001"})
    is_valid2, final_response2 = validate_response(response2, query2)
    log_response(logger, final_response2, is_valid2)
    print("Resposta (prescrição):", final_response2)


if __name__ == "__main__":
    main()
