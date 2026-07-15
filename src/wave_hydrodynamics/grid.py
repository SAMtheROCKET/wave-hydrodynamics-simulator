"""Build consistent spatial and temporal grids for wave animation."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from wave_hydrodynamics.constants import (
    DEFAULT_DEPTH_LEVEL_COUNT_INT,
    DEFAULT_HORIZONTAL_POINT_COUNT_INT,
    DEFAULT_PARTICLE_COLUMN_FRACTIONS_TUPLE,
    DEFAULT_TIME_FRAME_COUNT_INT,
)
from wave_hydrodynamics.models import (
    SimulationGrid,
    WaveInput,
    WaveProperties,
)
from wave_hydrodynamics.wave_base import (
    calculate_visualized_particle_depth,
)


def validate_grid_counts(
    horizontal_point_count_int: int,
    time_frame_count_int: int,
    depth_level_count_int: int,
) -> None:
    """Validate that every simulation grid contains at least two samples.

    Brief:
        Prevents degenerate spatial, temporal, or vertical grids.

    Args:
        horizontal_point_count_int: Number of horizontal surface samples.
        time_frame_count_int: Number of time samples over one period.
        depth_level_count_int: Number of particle reference elevations.

    Returns:
        None.

    Warnings:
        Each count must be an integer greater than or equal to two.
    """
    count_values_tuple = (
        horizontal_point_count_int,
        time_frame_count_int,
        depth_level_count_int,
    )
    if any(count_int < 2 for count_int in count_values_tuple):
        raise ValueError("All simulation grid counts must be at least two.")


def create_particle_reference_grid(
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
    depth_level_count_int: int,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Create mean particle coordinates at several columns and depth levels.

    Brief:
        Uses the seabed or conventional L/2 wave base as the visible limit.

    Args:
        wave_input_obj: Physical water depth.
        wave_properties_obj: Calculated local wavelength.
        depth_level_count_int: Number of mean elevations in each column.

    Returns:
        Tuple containing two-dimensional x and z reference-coordinate arrays.

    Warnings:
        Motion below L/2 is hidden only as an engineering visualization
        convention; the analytical solver does not force it to zero.
    """
    visualized_particle_depth_float = calculate_visualized_particle_depth(
        wave_input_obj,
        wave_properties_obj,
    )
    particle_reference_z_1d_ndarray = np.linspace(
        0.0,
        -visualized_particle_depth_float,
        depth_level_count_int,
        dtype=np.float64,
    )
    particle_column_x_1d_ndarray = np.asarray(
        DEFAULT_PARTICLE_COLUMN_FRACTIONS_TUPLE,
        dtype=np.float64,
    ) * wave_properties_obj.wavelength_float
    return np.meshgrid(
        particle_column_x_1d_ndarray,
        particle_reference_z_1d_ndarray,
    )


def create_simulation_grid(
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
    horizontal_point_count_int: int = DEFAULT_HORIZONTAL_POINT_COUNT_INT,
    time_frame_count_int: int = DEFAULT_TIME_FRAME_COUNT_INT,
    depth_level_count_int: int = DEFAULT_DEPTH_LEVEL_COUNT_INT,
) -> SimulationGrid:
    """Create one-wavelength, one-period grids and particle locations.

    Brief:
        Uses the local wavelength instead of the MATLAB deep-water domain.

    Args:
        wave_input_obj: Physical water depth and wave period.
        wave_properties_obj: Calculated local wavelength.
        horizontal_point_count_int: Number of free-surface x samples.
        time_frame_count_int: Number of animation times over one period.
        depth_level_count_int: Number of reference particle elevations.

    Returns:
        SimulationGrid containing surface, time, and particle coordinates.

    Warnings:
        Counts below two are invalid.
    """
    validate_grid_counts(
        horizontal_point_count_int,
        time_frame_count_int,
        depth_level_count_int,
    )
    horizontal_coordinates_ndarray = np.linspace(
        0.0, wave_properties_obj.wavelength_float,
        horizontal_point_count_int, dtype=np.float64,
    )
    time_coordinates_ndarray = np.linspace(
        0.0, wave_input_obj.wave_period_float,
        time_frame_count_int, dtype=np.float64,
    )
    particle_grid_tuple = create_particle_reference_grid(
        wave_input_obj,
        wave_properties_obj,
        depth_level_count_int,
    )
    return SimulationGrid(
        horizontal_coordinates_ndarray=horizontal_coordinates_ndarray,
        time_coordinates_ndarray=time_coordinates_ndarray,
        particle_reference_x_ndarray=particle_grid_tuple[0],
        particle_reference_z_ndarray=particle_grid_tuple[1],
    )
