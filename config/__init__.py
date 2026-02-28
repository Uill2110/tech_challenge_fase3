"""Configurações centralizadas do projeto."""

from config.settings import get_settings
from config.limits import ASSISTANT_LIMITS

__all__ = ["get_settings", "ASSISTANT_LIMITS"]
