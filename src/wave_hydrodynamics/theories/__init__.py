"""Provide pluggable wave-theory implementations behind one interface."""

from __future__ import annotations

from wave_hydrodynamics.theories.base import WaveTheory
from wave_hydrodynamics.theories.registry import (
    DEFAULT_WAVE_THEORY_NAME_STR,
    get_wave_theory,
    list_available_theory_names,
)

__all__ = [
    "DEFAULT_WAVE_THEORY_NAME_STR",
    "WaveTheory",
    "get_wave_theory",
    "list_available_theory_names",
]
