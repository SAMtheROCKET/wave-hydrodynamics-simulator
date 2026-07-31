"""Test the pluggable wave-theory interface and the Airy registry adapter."""

from __future__ import annotations

import numpy as np
import pytest

from wave_hydrodynamics.constants import (
    GRAVITY_ACCELERATION_FLOAT,
    SEAWATER_DENSITY_FLOAT,
)
from wave_hydrodynamics.kinematics import (
    calculate_free_surface_elevation,
    calculate_particle_state,
)
from wave_hydrodynamics.models import WaveInput
from wave_hydrodynamics.properties import calculate_wave_properties
from wave_hydrodynamics.theories import get_wave_theory
from wave_hydrodynamics.theories.airy import AIRY_THEORY_NAME_STR


def create_example_wave_input() -> WaveInput:
    """Build the historical MATLAB example used across the test suite."""
    return WaveInput(
        water_depth_float=12.0,
        wave_height_float=3.0,
        wave_period_float=6.0,
        gravity_acceleration_float=GRAVITY_ACCELERATION_FLOAT,
        water_density_float=SEAWATER_DENSITY_FLOAT,
    )


def test_default_theory_is_airy_with_expected_name() -> None:
    """Verify the registry defaults to the same Airy adapter singleton."""
    wave_theory_obj = get_wave_theory()
    assert wave_theory_obj.theory_name_str == AIRY_THEORY_NAME_STR
    assert get_wave_theory("airy") is wave_theory_obj


def test_unknown_theory_name_raises_value_error() -> None:
    """Verify an unregistered theory name fails with a clear message."""
    with pytest.raises(ValueError, match="Unknown wave theory"):
        get_wave_theory("stokes_v")


def test_airy_theory_wave_properties_match_direct_call() -> None:
    """Verify the adapter reproduces properties.calculate_wave_properties."""
    wave_input_obj = create_example_wave_input()
    wave_theory_obj = get_wave_theory()
    theory_properties_obj = wave_theory_obj.calculate_wave_properties(
        wave_input_obj
    )
    direct_properties_obj = calculate_wave_properties(wave_input_obj)
    assert theory_properties_obj == direct_properties_obj


def test_airy_theory_particle_state_matches_direct_call() -> None:
    """Verify the adapter reproduces kinematics.calculate_particle_state."""
    wave_input_obj = create_example_wave_input()
    wave_properties_obj = calculate_wave_properties(wave_input_obj)
    wave_theory_obj = get_wave_theory()
    theory_state_obj = wave_theory_obj.calculate_particle_state(
        2.0, -3.0, 1.5, wave_input_obj, wave_properties_obj
    )
    direct_state_obj = calculate_particle_state(
        2.0, -3.0, 1.5, wave_input_obj, wave_properties_obj
    )
    assert np.array_equal(
        theory_state_obj.horizontal_position_ndarray,
        direct_state_obj.horizontal_position_ndarray,
    )
    assert np.array_equal(
        theory_state_obj.vertical_position_ndarray,
        direct_state_obj.vertical_position_ndarray,
    )
    assert np.array_equal(
        theory_state_obj.dynamic_pressure_ndarray,
        direct_state_obj.dynamic_pressure_ndarray,
    )


def test_airy_theory_surface_elevation_matches_direct_call() -> None:
    """Verify the adapter reproduces the free-surface elevation function."""
    wave_input_obj = create_example_wave_input()
    wave_properties_obj = calculate_wave_properties(wave_input_obj)
    wave_theory_obj = get_wave_theory()
    horizontal_coordinates_ndarray = np.asarray([0.0, 5.0, 10.0])
    theory_elevation_ndarray = (
        wave_theory_obj.calculate_free_surface_elevation(
            horizontal_coordinates_ndarray,
            1.5,
            wave_input_obj,
            wave_properties_obj,
        )
    )
    direct_elevation_ndarray = calculate_free_surface_elevation(
        horizontal_coordinates_ndarray,
        1.5,
        wave_input_obj,
        wave_properties_obj,
    )
    assert np.array_equal(theory_elevation_ndarray, direct_elevation_ndarray)
