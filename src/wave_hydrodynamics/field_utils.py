"""Provide theory-generic visualization helpers shared by the CLI and GUI."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from wave_hydrodynamics.constants import DEFAULT_ORBIT_POINT_COUNT_INT
from wave_hydrodynamics.models import WaveInput, WaveProperties
from wave_hydrodynamics.theories import WaveTheory


def calculate_material_free_surface_coordinates(
    wave_theory_obj: WaveTheory,
    horizontal_reference_coordinates_arraylike: ArrayLike,
    time_float: float,
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Calculate phase-consistent material coordinates of the free surface.

    Brief:
        Reuses the active theory's particle state at z = 0 instead of
        assuming Airy orbit geometry, so it generalizes to any theory.

    Args:
        wave_theory_obj: Active wave-theory implementation.
        horizontal_reference_coordinates_arraylike: Mean surface x values
            in metres.
        time_float: Simulation time in seconds.
        wave_input_obj: Physical wave input values.
        wave_properties_obj: Calculated wave properties.

    Returns:
        Tuple containing displaced free-surface x and z coordinates in
        metres.

    Warnings:
        This is a Lagrangian visualization of the material surface, not a
        substitute for the Eulerian free-surface elevation.
    """
    horizontal_reference_coordinates_ndarray = np.asarray(
        horizontal_reference_coordinates_arraylike,
        dtype=np.float64,
    )
    surface_reference_z_ndarray = np.zeros_like(
        horizontal_reference_coordinates_ndarray
    )
    particle_state_obj = wave_theory_obj.calculate_particle_state(
        horizontal_reference_coordinates_ndarray,
        surface_reference_z_ndarray,
        time_float,
        wave_input_obj,
        wave_properties_obj,
    )
    return (
        particle_state_obj.horizontal_position_ndarray,
        particle_state_obj.vertical_position_ndarray,
    )


def calculate_orbit_path(
    wave_theory_obj: WaveTheory,
    reference_x_float: float,
    reference_z_float: float,
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
    sample_count_int: int = DEFAULT_ORBIT_POINT_COUNT_INT,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Sample one reference particle's path over a complete wave period.

    Brief:
        Replaces the closed-form Airy ellipse with numeric sampling of the
        active theory's particle state, so open (drifting) paths from
        higher-order theories render correctly too.

    Args:
        wave_theory_obj: Active wave-theory implementation.
        reference_x_float: Mean horizontal particle coordinate in metres.
        reference_z_float: Mean vertical particle coordinate in metres.
        wave_input_obj: Physical wave input values.
        wave_properties_obj: Calculated wave properties.
        sample_count_int: Number of time samples over one period.

    Returns:
        Tuple containing sampled particle x and z coordinates in metres.

    Warnings:
        The sampled path is only a one-period visualization aid, not a
        long-term drift trajectory.
    """
    time_samples_ndarray = np.linspace(
        0.0,
        wave_input_obj.wave_period_float,
        sample_count_int,
        dtype=np.float64,
    )
    horizontal_path_list: list[float] = []
    vertical_path_list: list[float] = []
    for time_float in time_samples_ndarray:
        particle_state_obj = wave_theory_obj.calculate_particle_state(
            reference_x_float,
            reference_z_float,
            float(time_float),
            wave_input_obj,
            wave_properties_obj,
        )
        horizontal_path_list.append(
            float(particle_state_obj.horizontal_position_ndarray)
        )
        vertical_path_list.append(
            float(particle_state_obj.vertical_position_ndarray)
        )
    return (
        np.asarray(horizontal_path_list, dtype=np.float64),
        np.asarray(vertical_path_list, dtype=np.float64),
    )
