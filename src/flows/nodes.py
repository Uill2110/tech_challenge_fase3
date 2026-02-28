"""Nós do grafo LangGraph (verificar exames, sugerir, alertar)."""

from typing import Dict, Any

from src.assistant.tools import get_pending_exams, get_patient_record


def node_receive_patient(state: Dict[str, Any]) -> Dict[str, Any]:
    """Nó de entrada: recebe informações do paciente e enriquece o estado."""
    patient = state.get("patient", {})
    patient_id = patient.get("id")
    if patient_id:
        record = get_patient_record(patient_id)
        state["patient_record"] = record
    return state


def node_check_exams(state: Dict[str, Any]) -> Dict[str, Any]:
    """Verifica exames pendentes do paciente."""
    patient_id = state.get("patient", {}).get("id")
    if not patient_id:
        state["exams_pending"] = []
        return state
    state["exams_pending"] = get_pending_exams(patient_id)
    return state


def node_suggest_treatment(state: Dict[str, Any]) -> Dict[str, Any]:
    """Sugere procedimentos/condutas com base no estado (sem prescrição direta)."""
    exams = state.get("exams_pending", [])
    patient_record = state.get("patient_record", {})
    suggestions = list(state.get("suggestions", []))
    if exams:
        suggestions.append(
            "Verificar exames pendentes com a equipe antes de prosseguir com conduta."
        )
    if patient_record and patient_record.get("history"):
        suggestions.append(
            "Considerar histórico do paciente nos protocolos. Validar com médico."
        )
    if not suggestions:
        suggestions.append("Nenhuma sugestão automatizada. Consultar protocolos e médico.")
    state["suggestions"] = suggestions
    return state


def node_emit_alerts(state: Dict[str, Any]) -> Dict[str, Any]:
    """Emite alertas para a equipe (ex.: exames pendentes críticos)."""
    exams = state.get("exams_pending", [])
    state["alerts"] = [] if not exams else [{"type": "exams_pending", "count": len(exams)}]
    return state
