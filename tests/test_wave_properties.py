"""Test the translated bulk wave calculations against the MATLAB example."""

from __future__ import annotations

import math

from wave_hydrodynamics.constants import (
    GRAVITY_ACCELERATION_FLOAT,
    SEAWATER_DENSITY_FLOAT,
)
from wave_hydrodynamics.models import WaveInput
from wave_hydrodynamics.properties import calculate_wave_properties


def create_example_wave_input() -> WaveInput:
    """Create the d=12 m, H=3 m, T=6 s example used in the presentation."""
    return WaveInput(
        water_depth_float=12.0,
        wave_height_float=3.0,
        wave_period_float=6.0,
        gravity_acceleration_float=GRAVITY_ACCELERATION_FLOAT,
        water_density_float=SEAWATER_DENSITY_FLOAT,
    )


def test_example_case_matches_expected_bulk_values() -> None:
    """Verify the solver reproduces the known example calculation."""
    wave_input_obj = create_example_wave_input()
    wave_properties_obj = calculate_wave_properties(wave_input_obj)
    assert math.isclose(
        wave_properties_obj.wavelength_float,
        50.733,
        rel_tol=2.0e-5,
    )
    assert wave_properties_obj.water_depth_regime_str == "INTERMEDIATE WATER"
    assert math.isclose(
        wave_properties_obj.group_celerity_float,
        5.5176,
        rel_tol=2.0e-5,
    )


def test_local_and_deep_water_energy_flux_are_conserved() -> None:
    """Verify the shoaling transformation preserves idealized energy flux."""
    wave_input_obj = create_example_wave_input()
    wave_properties_obj = calculate_wave_properties(wave_input_obj)
    assert math.isclose(
        wave_properties_obj.energy_flux_float,
        wave_properties_obj.deep_water_energy_flux_float,
        rel_tol=1.0e-12,
    )
