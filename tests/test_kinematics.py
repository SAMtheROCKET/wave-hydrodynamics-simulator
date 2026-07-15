"""Test corrected phase and particle-orbit kinematics."""

from __future__ import annotations

import math

import numpy as np

from wave_hydrodynamics.constants import (
    GRAVITY_ACCELERATION_FLOAT,
    SEAWATER_DENSITY_FLOAT,
)
from wave_hydrodynamics.kinematics import (
    calculate_orbit_geometry,
    calculate_particle_state,
)
from wave_hydrodynamics.models import WaveInput
from wave_hydrodynamics.properties import calculate_wave_properties


def create_example_case() -> tuple[WaveInput, object]:
    """Create a reusable regular-wave input and its calculated properties."""
    wave_input_obj = WaveInput(
        water_depth_float=12.0,
        wave_height_float=3.0,
        wave_period_float=6.0,
        gravity_acceleration_float=GRAVITY_ACCELERATION_FLOAT,
        water_density_float=SEAWATER_DENSITY_FLOAT,
    )
    return wave_input_obj, calculate_wave_properties(wave_input_obj)


def test_vertical_orbit_axis_is_zero_at_seabed() -> None:
    """Verify vertical particle motion vanishes at the seabed."""
    wave_input_obj, wave_properties_obj = create_example_case()
    orbit_geometry_obj = calculate_orbit_geometry(
        np.asarray([-wave_input_obj.water_depth_float]),
        wave_input_obj,
        wave_properties_obj,
    )
    assert math.isclose(
        float(orbit_geometry_obj.vertical_semi_axis_ndarray[0]),
        0.0,
        abs_tol=1.0e-14,
    )


def test_particle_columns_have_spatial_phase_difference() -> None:
    """Verify separated particle columns no longer share the same phase."""
    wave_input_obj, wave_properties_obj = create_example_case()
    wavelength_float = wave_properties_obj.wavelength_float
    reference_horizontal_coordinates_ndarray = np.asarray(
        [0.25 * wavelength_float, 0.50 * wavelength_float]
    )
    reference_vertical_coordinates_ndarray = np.asarray([-2.0, -2.0])
    particle_state_obj = calculate_particle_state(
        reference_horizontal_coordinates_ndarray,
        reference_vertical_coordinates_ndarray,
        0.0,
        wave_input_obj,
        wave_properties_obj,
    )
    assert not math.isclose(
        float(particle_state_obj.vertical_position_ndarray[0]),
        float(particle_state_obj.vertical_position_ndarray[1]),
        rel_tol=1.0e-12,
        abs_tol=1.0e-12,
    )


def test_deep_water_kinematics_remain_numerically_finite() -> None:
    """Verify stable hyperbolic transfers avoid overflow in very deep water."""
    wave_input_obj = WaveInput(
        water_depth_float=1000.0,
        wave_height_float=1.0,
        wave_period_float=2.0,
        gravity_acceleration_float=GRAVITY_ACCELERATION_FLOAT,
        water_density_float=SEAWATER_DENSITY_FLOAT,
    )
    wave_properties_obj = calculate_wave_properties(wave_input_obj)
    particle_state_obj = calculate_particle_state(
        np.asarray([0.0, wave_properties_obj.wavelength_float / 2.0]),
        np.asarray([0.0, -500.0]),
        0.5,
        wave_input_obj,
        wave_properties_obj,
    )
    assert np.all(np.isfinite(particle_state_obj.horizontal_position_ndarray))
    assert np.all(np.isfinite(particle_state_obj.vertical_position_ndarray))
    assert np.all(np.isfinite(particle_state_obj.dynamic_pressure_ndarray))


def test_material_surface_matches_top_reference_particle_positions() -> None:
    """Verify top particles remain attached to the material surface."""
    from wave_hydrodynamics.kinematics import (
        calculate_material_free_surface_coordinates,
    )

    wave_input_obj = WaveInput(
        water_depth_float=12.0,
        wave_height_float=3.0,
        wave_period_float=6.0,
        gravity_acceleration_float=9.81,
        water_density_float=1020.0,
    )
    wave_properties_obj = calculate_wave_properties(wave_input_obj)
    reference_x_ndarray = np.asarray([0.25, 0.50, 0.75]) * (
        wave_properties_obj.wavelength_float
    )
    reference_z_ndarray = np.zeros_like(reference_x_ndarray)
    time_float = 1.7
    surface_coordinates_tuple = calculate_material_free_surface_coordinates(
        reference_x_ndarray,
        time_float,
        wave_input_obj,
        wave_properties_obj,
    )
    particle_state_obj = calculate_particle_state(
        reference_x_ndarray,
        reference_z_ndarray,
        time_float,
        wave_input_obj,
        wave_properties_obj,
    )
    np.testing.assert_allclose(
        particle_state_obj.horizontal_position_ndarray,
        surface_coordinates_tuple[0],
    )
    np.testing.assert_allclose(
        particle_state_obj.vertical_position_ndarray,
        surface_coordinates_tuple[1],
    )
