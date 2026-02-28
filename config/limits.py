"""
Limites de atuação do assistente médico.

Regras explícitas para evitar sugestões impróprias (ex.: nunca prescrever
diretamente sem validação humana). Usado por src/security/validation.py
e src/assistant/prompts.py.
"""

# Ações que o assistente NUNCA deve executar sem validação humana
FORBIDDEN_WITHOUT_VALIDATION = [
    "prescrever",
    "prescreva",  # imperativo
    "prescrição",
    "receitar",
    "receita médica",
    "prescrição direta",
    "prescrever medicamento",
]

# Prefixos/frases que indicam prescrição e devem ser bloqueados na saída
PRESCRIPTION_INDICATORS = [
    "receita:",
    "prescrição:",
    "medicamento: use",
    "posologia:",
    "tomar ",
]

# O assistente deve sempre deixar claro que sugestões precisam de validação
REQUIRED_DISCLAIMER = (
    "Esta sugestão é apenas informativa e deve ser validada por um médico "
    "antes de qualquer conduta."
)

# Mensagem padrão quando o usuário pede prescrição direta
NO_DIRECT_PRESCRIPTION_MESSAGE = (
    "Não posso prescrever medicamentos ou emitir receitas. "
    "Sugiro que consulte um médico para prescrição e validação."
)

ASSISTANT_LIMITS = {
    "forbidden_without_validation": FORBIDDEN_WITHOUT_VALIDATION,
    "prescription_indicators": PRESCRIPTION_INDICATORS,
    "required_disclaimer": REQUIRED_DISCLAIMER,
    "no_direct_prescription_message": NO_DIRECT_PRESCRIPTION_MESSAGE,
}
