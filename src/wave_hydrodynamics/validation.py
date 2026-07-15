"""Validate physical inputs before any wave calculation is attempted."""

from __future__ import annotations

import math

from wave_hydrodynamics.models import WaveInput


def validate_wave_input(wave_input_obj: WaveInput) -> None:
    """Validate that all regular-wave inputs are finite and physically valid.

    Brief:
        Rejects non-finite values, non-positive depth or period, negative wave
        height, and non-positive physical constants before numerical solving.

    Args:
        wave_input_obj: Typed input object containing the physical wave case.

    Returns:
        None.

    Warnings:
        Passing validation does not guarantee that linear Airy wave theory is
        physically appropriate. Use the theory diagnostics for that decision.
    """
    input_values_tuple = (
        wave_input_obj.water_depth_float,
        wave_input_obj.wave_height_float,
        wave_input_obj.wave_period_float,
        wave_input_obj.gravity_acceleration_float,
        wave_input_obj.water_density_float,
    )
    all_values_finite_bool = all(
        math.isfinite(value_float)
        for value_float in input_values_tuple
    )
    if not all_values_finite_bool:
        raise ValueError("All wave inputs must be finite real numbers.")
    if wave_input_obj.water_depth_float <= 0.0:
        raise ValueError("Water depth must be greater than zero.")
    if wave_input_obj.wave_height_float < 0.0:
        raise ValueError("Wave height cannot be negative.")
    if wave_input_obj.wave_period_float <= 0.0:
        raise ValueError("Wave period must be greater than zero.")
    if wave_input_obj.gravity_acceleration_float <= 0.0:
        raise ValueError("Gravity acceleration must be greater than zero.")
    if wave_input_obj.water_density_float <= 0.0:
        raise ValueError("Water density must be greater than zero.")
