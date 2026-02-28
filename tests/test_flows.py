"""Testes dos fluxos LangGraph."""

import pytest
from src.flows.nodes import (
    node_receive_patient,
    node_check_exams,
    node_suggest_treatment,
    node_emit_alerts,
)


def test_node_receive_patient_empty() -> None:
    state = {"patient": {}}
    out = node_receive_patient(state)
    assert "patient" in out


def test_node_check_exams_no_id() -> None:
    state = {"patient": {}}
    out = node_check_exams(state)
    assert out["exams_pending"] == []


def test_node_emit_alerts() -> None:
    state = {"exams_pending": ["exame1", "exame2"]}
    out = node_emit_alerts(state)
    assert "alerts" in out
    assert out["alerts"][0]["type"] == "exams_pending"
    assert out["alerts"][0]["count"] == 2


def test_node_suggest_treatment() -> None:
    state = {"exams_pending": [], "patient_record": {}, "suggestions": []}
    out = node_suggest_treatment(state)
    assert "suggestions" in out
    assert len(out["suggestions"]) >= 1
    assert "médico" in out["suggestions"][0].lower() or "protocolos" in out["suggestions"][0].lower()
