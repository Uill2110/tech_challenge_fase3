"""Assistente médico com LangChain (pipeline + LLM customizada)."""

from src.assistant.chain import build_assistant_chain
from src.assistant.prompts import SYSTEM_PROMPT

__all__ = ["build_assistant_chain", "SYSTEM_PROMPT"]
