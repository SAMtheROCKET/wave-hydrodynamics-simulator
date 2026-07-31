"""Look up the active wave-theory implementation by registered name."""

from __future__ import annotations

from wave_hydrodynamics.theories.airy import AiryWaveTheory
from wave_hydrodynamics.theories.base import WaveTheory

DEFAULT_WAVE_THEORY_NAME_STR: str = "airy"

_WAVE_THEORY_REGISTRY_DICT: dict[str, WaveTheory] = {
    "airy": AiryWaveTheory(),
}


def list_available_theory_names() -> tuple[str, ...]:
    """List every wave-theory name currently registered.

    Brief:
        Exposes the registry keys for diagnostics and error messages.

    Args:
        None.

    Returns:
        Tuple of registered theory name strings.

    Warnings:
        None.
    """
    return tuple(_WAVE_THEORY_REGISTRY_DICT.keys())


def get_wave_theory(
    theory_name_str: str = DEFAULT_WAVE_THEORY_NAME_STR,
) -> WaveTheory:
    """Look up a registered wave-theory implementation by name.

    Brief:
        Centralizes theory selection so call sites never import a specific
        theory implementation directly.

    Args:
        theory_name_str: Registered theory name, defaulting to Airy.

    Returns:
        WaveTheory implementation matching the requested name.

    Warnings:
        Raises ValueError when the requested name is not registered.
    """
    try:
        return _WAVE_THEORY_REGISTRY_DICT[theory_name_str]
    except KeyError as error_obj:
        available_names_str = ", ".join(list_available_theory_names())
        raise ValueError(
            f"Unknown wave theory {theory_name_str!r}. "
            f"Available theories: {available_names_str}."
        ) from error_obj
