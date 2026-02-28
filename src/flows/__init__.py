"""Fluxos LangGraph (decisão automatizada: paciente -> exames/alertas/tratamento)."""

from src.flows.clinical_flow import build_clinical_flow

__all__ = ["build_clinical_flow"]
