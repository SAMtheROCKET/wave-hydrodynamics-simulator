"""Validate representative shallow, intermediate, and deep-water cases."""

from __future__ import annotations

import math

from wave_hydrodynamics.constants import (
    GRAVITY_ACCELERATION_FLOAT,
    SEAWATER_DENSITY_FLOAT,
)
from wave_hydrodynamics.grid import create_simulation_grid
from wave_hydrodynamics.kinematics import calculate_orbit_geometry
from wave_hydrodynamics.models import WaveInput
from wave_hydrodynamics.properties import calculate_wave_properties
from wave_hydrodynamics.wave_base import calculate_wave_base_depth


def create_reference_wave_input(
    water_depth_float: float,
    wave_height_float: float,
    wave_period_float: float,
) -> WaveInput:
    """Create a standard reference input using project physical constants."""
    return WaveInput(
        water_depth_float=water_depth_float,
        wave_height_float=wave_height_float,
        wave_period_float=wave_period_float,
        gravity_acceleration_float=GRAVITY_ACCELERATION_FLOAT,
        water_density_float=SEAWATER_DENSITY_FLOAT,
    )


def test_deep_water_case_matches_analytical_deep_water_limit() -> None:
    """Match the analytical deep-water wavelength g*T^2/(2*pi)."""
    wave_input_obj = create_reference_wave_input(100.0, 1.8, 6.0)
    wave_properties_obj = calculate_wave_properties(wave_input_obj)
    assert wave_properties_obj.water_depth_regime_str == "DEEP WATER"
    deep_water_wavelength_float = (
        GRAVITY_ACCELERATION_FLOAT * 6.0**2 / (2.0 * math.pi)
    )
    assert math.isclose(
        wave_properties_obj.wavelength_float,
        deep_water_wavelength_float,
        rel_tol=1.0e-8,
    )
    assert math.isclose(
        wave_properties_obj.group_velocity_factor_float,
        0.5,
        abs_tol=1.0e-6,
    )


def test_intermediate_case_matches_usace_tabulated_wavelength() -> None:
    """Match the USACE d=2.5 m, T=10 s wavelength value of about 48.7 m."""
    wave_input_obj = create_reference_wave_input(2.5, 1.0, 10.0)
    wave_properties_obj = calculate_wave_properties(wave_input_obj)
    assert wave_properties_obj.water_depth_regime_str == "INTERMEDIATE WATER"
    assert math.isclose(
        wave_properties_obj.wavelength_float,
        48.7,
        abs_tol=0.02,
    )


def test_shallow_case_matches_shallow_water_celerity_limit() -> None:
    """Match the shallow-water asymptote C = sqrt(g*d) within 0.3 percent."""
    wave_input_obj = create_reference_wave_input(1.0, 0.2, 20.0)
    wave_properties_obj = calculate_wave_properties(wave_input_obj)
    shallow_celerity_float = math.sqrt(GRAVITY_ACCELERATION_FLOAT)
    assert wave_properties_obj.water_depth_regime_str == "SHALLOW WATER"
    assert math.isclose(
        wave_properties_obj.phase_celerity_float,
        shallow_celerity_float,
        rel_tol=3.0e-3,
    )
    assert math.isclose(
        wave_properties_obj.group_velocity_factor_float,
        1.0,
        rel_tol=4.0e-3,
    )


def test_deep_water_visualization_stops_at_conventional_wave_base() -> None:
    """Stop rendered particle rows at L/2 without changing the exact solver."""
    wave_input_obj = create_reference_wave_input(100.0, 1.8, 6.0)
    wave_properties_obj = calculate_wave_properties(wave_input_obj)
    simulation_grid_obj = create_simulation_grid(
        wave_input_obj,
        wave_properties_obj,
    )
    wave_base_depth_float = calculate_wave_base_depth(
        wave_properties_obj.wavelength_float
    )
    assert math.isclose(
        simulation_grid_obj.particle_reference_z_ndarray.min(),
        -wave_base_depth_float,
        rel_tol=1.0e-12,
    )


def test_airy_motion_at_wave_base_is_small_but_not_zero() -> None:
    """Verify the exact Airy orbit remains nonzero at the L/2 wave base."""
    wave_input_obj = create_reference_wave_input(100.0, 1.8, 6.0)
    wave_properties_obj = calculate_wave_properties(wave_input_obj)
    wave_base_depth_float = calculate_wave_base_depth(
        wave_properties_obj.wavelength_float
    )
    orbit_geometry_obj = calculate_orbit_geometry(
        [0.0, -wave_base_depth_float],
        wave_input_obj,
        wave_properties_obj,
    )
    surface_axis_float = float(
        orbit_geometry_obj.horizontal_semi_axis_ndarray[0]
    )
    wave_base_axis_float = float(
        orbit_geometry_obj.horizontal_semi_axis_ndarray[1]
    )
    amplitude_ratio_float = wave_base_axis_float / surface_axis_float
    assert 0.0 < amplitude_ratio_float < 0.05
