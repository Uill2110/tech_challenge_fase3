"""Fluxo clínico: ao receber informações do paciente, acionar etapas (exames, alertas, sugestões)."""

from typing import Optional, Any, TypedDict

from src.flows.nodes import (
    node_receive_patient,
    node_check_exams,
    node_suggest_treatment,
    node_emit_alerts,
)


class ClinicalState(TypedDict, total=False):
    """Estado do fluxo clínico LangGraph."""
    patient: dict
    patient_record: dict
    exams_pending: list
    suggestions: list
    alerts: list


def build_clinical_flow() -> Any:
    """
    Constrói o grafo LangGraph do fluxo clínico.

    Nós: receber paciente -> verificar exames pendentes -> sugerir tratamento -> emitir alertas.
    Coordenado com LangChain/LangGraph.

    Returns:
        Grafo compilado (StateGraph) pronto para invoke.
    """
    try:
        from langgraph.graph import StateGraph, START, END
    except ImportError:
        return None

    graph = StateGraph(ClinicalState)
    graph.add_node("receive_patient", node_receive_patient)
    graph.add_node("check_exams", node_check_exams)
    graph.add_node("suggest_treatment", node_suggest_treatment)
    graph.add_node("emit_alerts", node_emit_alerts)

    graph.set_entry_point("receive_patient")
    graph.add_edge("receive_patient", "check_exams")
    graph.add_edge("check_exams", "suggest_treatment")
    graph.add_edge("suggest_treatment", "emit_alerts")
    graph.set_finish_point("emit_alerts")

    return graph.compile()


def run_flow(flow: Any, patient_info: dict) -> dict:
    """
    Executa o fluxo com informações do paciente.

    Args:
        flow: Grafo retornado por build_clinical_flow.
        patient_info: Dados do paciente (id, contexto).

    Returns:
        Estado final (exames pendentes, sugestões, alertas).
    """
    if flow is None:
        return {"patient_info": patient_info, "placeholder": True}
    try:
        result = flow.invoke({"patient": patient_info})
        return dict(result) if result else {}
    except Exception:
        return {"patient_info": patient_info, "error": True}
