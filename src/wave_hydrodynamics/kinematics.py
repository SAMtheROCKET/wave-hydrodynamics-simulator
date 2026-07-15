"""Calculate phase-consistent Airy-wave surface and particle kinematics."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

from wave_hydrodynamics.hyperbolic import (
    calculate_cosh_over_cosh_transfer,
    calculate_cosh_over_sinh_transfer,
    calculate_sinh_over_sinh_transfer,
    calculate_stokes_depth_transfer,
)
from wave_hydrodynamics.models import (
    ParticleOrbitGeometry,
    ParticleState,
    WaveInput,
    WaveProperties,
)


def convert_to_float_array(
    values_arraylike: ArrayLike,
) -> NDArray[np.float64]:
    """Convert array-like numerical values into a float64 NumPy array.

    Brief:
        Centralizes the repeated typed array conversion used by kinematics.

    Args:
        values_arraylike: Scalar or array-like numerical input values.

    Returns:
        NumPy float64 array.

    Warnings:
        NumPy raises an error when values cannot be converted to floats.
    """
    return np.asarray(values_arraylike, dtype=np.float64)

def calculate_wave_phase(
    horizontal_coordinates_arraylike: ArrayLike,
    time_float: float,
    wave_properties_obj: WaveProperties,
) -> NDArray[np.float64]:
    """Calculate progressive-wave phase at arbitrary horizontal coordinates.

    Brief:
        Evaluates k*x - omega*t so every particle column has the correct phase.

    Args:
        horizontal_coordinates_arraylike: Horizontal coordinates in metres.
        time_float: Simulation time in seconds.
        wave_properties_obj: Calculated wave number and angular frequency.

    Returns:
        NumPy array of wave phase values in radians.

    Warnings:
        The sign convention represents propagation in the positive x direction.
    """
    horizontal_coordinates_ndarray = np.asarray(
        horizontal_coordinates_arraylike,
        dtype=np.float64,
    )
    return (
        wave_properties_obj.wave_number_float
        * horizontal_coordinates_ndarray
        - wave_properties_obj.angular_frequency_float
        * time_float
    )


def calculate_free_surface_elevation(
    horizontal_coordinates_arraylike: ArrayLike,
    time_float: float,
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
) -> NDArray[np.float64]:
    """Calculate free-surface elevation relative to mean sea level.

    Brief:
        Uses eta = a*cos(k*x - omega*t) with mean sea level fixed at z = 0.

    Args:
        horizontal_coordinates_arraylike: Horizontal coordinates in metres.
        time_float: Simulation time in seconds.
        wave_input_obj: Physical wave height and related inputs.
        wave_properties_obj: Calculated phase properties.

    Returns:
        Free-surface elevation array in metres.

    Warnings:
        This is a first-order regular-wave free surface.
    """
    wave_phase_ndarray = calculate_wave_phase(
        horizontal_coordinates_arraylike,
        time_float,
        wave_properties_obj,
    )
    wave_amplitude_float = wave_input_obj.wave_height_float / 2.0
    return wave_amplitude_float * np.cos(wave_phase_ndarray)


def calculate_material_free_surface_coordinates(
    horizontal_reference_coordinates_arraylike: ArrayLike,
    time_float: float,
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Calculate phase-consistent material coordinates of the free surface.

    Brief:
        Applies the same first-order displacement field to mean-surface
        particles so plotted surface particles remain attached to the curve.

    Args:
        horizontal_reference_coordinates_arraylike: Mean surface x values in m.
        time_float: Simulation time in seconds.
        wave_input_obj: Physical wave input values.
        wave_properties_obj: Calculated finite-depth wave properties.

    Returns:
        Tuple containing displaced free-surface x and z coordinates in metres.

    Warnings:
        This is a first-order Lagrangian visualization of the material surface.
    """
    horizontal_reference_coordinates_ndarray = np.asarray(
        horizontal_reference_coordinates_arraylike,
        dtype=np.float64,
    )
    surface_reference_z_ndarray = np.zeros_like(
        horizontal_reference_coordinates_ndarray
    )
    wave_phase_ndarray = calculate_wave_phase(
        horizontal_reference_coordinates_ndarray,
        time_float,
        wave_properties_obj,
    )
    orbit_geometry_obj = calculate_orbit_geometry(
        surface_reference_z_ndarray,
        wave_input_obj,
        wave_properties_obj,
    )
    displacement_values_tuple = calculate_particle_displacements(
        wave_phase_ndarray,
        orbit_geometry_obj,
    )
    return (
        horizontal_reference_coordinates_ndarray
        + displacement_values_tuple[0],
        displacement_values_tuple[1],
    )


def validate_particle_reference_elevations(
    reference_vertical_coordinates_ndarray: NDArray[np.float64],
    water_depth_float: float,
) -> None:
    """Validate that mean particle elevations lie inside the water column.

    Brief:
        Enforces the coordinate convention z = 0 at MSL and z = -d at seabed.

    Args:
        reference_vertical_coordinates_ndarray: Mean particle elevations in m.
        water_depth_float: Still-water depth in metres.

    Returns:
        None.

    Warnings:
        Values outside the still-water column are rejected.
    """
    if np.any(reference_vertical_coordinates_ndarray > 0.0):
        raise ValueError("Particle reference elevations cannot exceed MSL.")
    if np.any(reference_vertical_coordinates_ndarray < -water_depth_float):
        raise ValueError(
            "Particle reference elevations cannot be below the seabed."
        )


def calculate_orbit_geometry(
    reference_vertical_coordinates_arraylike: ArrayLike,
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
) -> ParticleOrbitGeometry:
    """Calculate horizontal and vertical particle-orbit semi-axes.

    Brief:
        Computes depth-dependent orbits in the corrected MSL coordinate system.

    Args:
        reference_vertical_coordinates_arraylike: Mean elevations in metres.
        wave_input_obj: Physical water depth and wave height.
        wave_properties_obj: Calculated finite-depth wave number.

    Returns:
        ParticleOrbitGeometry containing horizontal and vertical semi-axes.

    Warnings:
        Coordinates must lie between the seabed and mean sea level.
    """
    reference_vertical_coordinates_ndarray = np.asarray(
        reference_vertical_coordinates_arraylike,
        dtype=np.float64,
    )
    water_depth_float = wave_input_obj.water_depth_float
    validate_particle_reference_elevations(
        reference_vertical_coordinates_ndarray,
        water_depth_float,
    )
    wave_amplitude_float = wave_input_obj.wave_height_float / 2.0
    wave_number_float = wave_properties_obj.wave_number_float
    depth_argument_ndarray = wave_number_float * (
        water_depth_float + reference_vertical_coordinates_ndarray
    )
    full_depth_argument_float = wave_number_float * water_depth_float
    horizontal_transfer_ndarray = calculate_cosh_over_sinh_transfer(
        depth_argument_ndarray, full_depth_argument_float
    )
    vertical_transfer_ndarray = calculate_sinh_over_sinh_transfer(
        depth_argument_ndarray, full_depth_argument_float
    )
    return ParticleOrbitGeometry(
        horizontal_semi_axis_ndarray=(
            wave_amplitude_float * horizontal_transfer_ndarray
        ),
        vertical_semi_axis_ndarray=(
            wave_amplitude_float * vertical_transfer_ndarray
        ),
    )


def calculate_particle_displacements(
    wave_phase_ndarray: NDArray[np.float64],
    orbit_geometry_obj: ParticleOrbitGeometry,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Calculate first-order horizontal and vertical particle displacements.

    Brief:
        Evaluates analytical sinusoidal excursions with uniform phase.

    Args:
        wave_phase_ndarray: Local progressive-wave phase values in radians.
        orbit_geometry_obj: Depth-dependent orbit semi-axis geometry.

    Returns:
        Tuple of horizontal and vertical displacement arrays in metres.

    Warnings:
        Excursions are first-order Lagrangian approximations.
    """
    horizontal_displacement_ndarray = (
        -orbit_geometry_obj.horizontal_semi_axis_ndarray
        * np.sin(wave_phase_ndarray)
    )
    vertical_displacement_ndarray = (
        orbit_geometry_obj.vertical_semi_axis_ndarray
        * np.cos(wave_phase_ndarray)
    )
    return horizontal_displacement_ndarray, vertical_displacement_ndarray


def calculate_particle_velocities(
    wave_phase_ndarray: NDArray[np.float64],
    orbit_geometry_obj: ParticleOrbitGeometry,
    angular_frequency_float: float,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Calculate first-order horizontal and vertical particle velocities.

    Brief:
        Differentiates the analytical displacement field with respect to time.

    Args:
        wave_phase_ndarray: Local progressive-wave phase values in radians.
        orbit_geometry_obj: Depth-dependent orbit semi-axis geometry.
        angular_frequency_float: Angular frequency in radians per second.

    Returns:
        Tuple of horizontal and vertical velocity arrays in m/s.

    Warnings:
        Velocities neglect currents and finite-amplitude corrections.
    """
    horizontal_velocity_ndarray = (
        angular_frequency_float
        * orbit_geometry_obj.horizontal_semi_axis_ndarray
        * np.cos(wave_phase_ndarray)
    )
    vertical_velocity_ndarray = (
        angular_frequency_float
        * orbit_geometry_obj.vertical_semi_axis_ndarray
        * np.sin(wave_phase_ndarray)
    )
    return horizontal_velocity_ndarray, vertical_velocity_ndarray


def calculate_particle_accelerations(
    wave_phase_ndarray: NDArray[np.float64],
    orbit_geometry_obj: ParticleOrbitGeometry,
    angular_frequency_float: float,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Calculate first-order horizontal and vertical particle accelerations.

    Brief:
        Differentiates the linear orbital velocity field with respect to time.

    Args:
        wave_phase_ndarray: Local progressive-wave phase values in radians.
        orbit_geometry_obj: Depth-dependent orbit semi-axis geometry.
        angular_frequency_float: Angular frequency in radians per second.

    Returns:
        Tuple of horizontal and vertical acceleration arrays in m/s^2.

    Warnings:
        Accelerations are local first-order Airy-wave quantities.
    """
    squared_frequency_float = angular_frequency_float**2
    horizontal_acceleration_ndarray = (
        squared_frequency_float
        * orbit_geometry_obj.horizontal_semi_axis_ndarray
        * np.sin(wave_phase_ndarray)
    )
    vertical_acceleration_ndarray = (
        -squared_frequency_float
        * orbit_geometry_obj.vertical_semi_axis_ndarray
        * np.cos(wave_phase_ndarray)
    )
    return horizontal_acceleration_ndarray, vertical_acceleration_ndarray


def calculate_dynamic_pressure(
    reference_vertical_coordinates_arraylike: ArrayLike,
    cosine_phase_arraylike: ArrayLike,
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
) -> NDArray[np.float64]:
    """Calculate first-order dynamic pressure relative to hydrostatic pressure.

    Brief:
        Evaluates the linear-wave pressure fluctuation below mean sea level.

    Args:
        reference_vertical_coordinates_arraylike: Mean z elevations in metres.
        cosine_phase_arraylike: Cosine of local progressive-wave phase.
        wave_input_obj: Physical wave height, density, depth, and gravity.
        wave_properties_obj: Calculated local wave number.

    Returns:
        Dynamic pressure array in pascals.

    Warnings:
        This is the linear dynamic component, not total absolute pressure.
    """
    reference_vertical_coordinates_ndarray = np.asarray(
        reference_vertical_coordinates_arraylike,
        dtype=np.float64,
    )
    cosine_phase_ndarray = np.asarray(
        cosine_phase_arraylike,
        dtype=np.float64,
    )
    wave_number_float = wave_properties_obj.wave_number_float
    water_depth_float = wave_input_obj.water_depth_float
    depth_argument_ndarray = wave_number_float * (
        water_depth_float + reference_vertical_coordinates_ndarray
    )
    full_depth_argument_float = wave_number_float * water_depth_float
    vertical_transfer_ndarray = calculate_cosh_over_cosh_transfer(
        depth_argument_ndarray, full_depth_argument_float
    )
    wave_amplitude_float = wave_input_obj.wave_height_float / 2.0
    return (
        wave_input_obj.water_density_float
        * wave_input_obj.gravity_acceleration_float
        * wave_amplitude_float
        * vertical_transfer_ndarray
        * cosine_phase_ndarray
    )


def calculate_particle_motion_components(
    reference_x_ndarray: NDArray[np.float64],
    reference_z_ndarray: NDArray[np.float64],
    time_float: float,
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
) -> tuple[NDArray[np.float64], ...]:
    """Calculate displacement, velocity, and acceleration component arrays.

    Brief:
        Evaluates the analytical orbit geometry and phase once for reuse.

    Args:
        reference_x_ndarray: Mean horizontal coordinates in metres.
        reference_z_ndarray: Mean vertical coordinates in metres.
        time_float: Simulation time in seconds.
        wave_input_obj: Physical wave case.
        wave_properties_obj: Calculated finite-depth wave properties.
    Returns:
        Six arrays: horizontal and vertical displacement, velocity, and
        acceleration.

    Warnings:
        Components are first-order Airy-wave quantities.
    """
    orbit_geometry_obj = calculate_orbit_geometry(
        reference_z_ndarray, wave_input_obj, wave_properties_obj
    )
    wave_phase_ndarray = calculate_wave_phase(
        reference_x_ndarray, time_float, wave_properties_obj
    )
    displacement_tuple = calculate_particle_displacements(
        wave_phase_ndarray, orbit_geometry_obj
    )
    velocity_tuple = calculate_particle_velocities(
        wave_phase_ndarray,
        orbit_geometry_obj,
        wave_properties_obj.angular_frequency_float,
    )
    acceleration_tuple = calculate_particle_accelerations(
        wave_phase_ndarray,
        orbit_geometry_obj,
        wave_properties_obj.angular_frequency_float,
    )
    return (*displacement_tuple, *velocity_tuple, *acceleration_tuple)


def build_particle_state(
    reference_x_ndarray: NDArray[np.float64],
    reference_z_ndarray: NDArray[np.float64],
    motion_components_tuple: tuple[NDArray[np.float64], ...],
    dynamic_pressure_ndarray: NDArray[np.float64],
) -> ParticleState:
    """Build the public particle-state model from calculated component arrays.

    Brief:
        Keeps model construction separate from kinematic calculations.

    Args:
        reference_x_ndarray: Mean horizontal coordinates in metres.
        reference_z_ndarray: Mean vertical coordinates in metres.
        motion_components_tuple: Six displacement, velocity, and acceleration
            component arrays.
        dynamic_pressure_ndarray: Dynamic pressure values in pascals.

    Returns:
        Complete ParticleState object.

    Warnings:
        Component ordering follows calculate_particle_motion_components.
    """
    return ParticleState(
        horizontal_position_ndarray=(
            reference_x_ndarray + motion_components_tuple[0]
        ),
        vertical_position_ndarray=(
            reference_z_ndarray + motion_components_tuple[1]
        ),
        horizontal_velocity_ndarray=motion_components_tuple[2],
        vertical_velocity_ndarray=motion_components_tuple[3],
        horizontal_acceleration_ndarray=motion_components_tuple[4],
        vertical_acceleration_ndarray=motion_components_tuple[5],
        dynamic_pressure_ndarray=dynamic_pressure_ndarray,
    )


def calculate_particle_state(
    reference_horizontal_coordinates_arraylike: ArrayLike,
    reference_vertical_coordinates_arraylike: ArrayLike,
    time_float: float,
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
) -> ParticleState:
    """Calculate phase-correct particle state at arbitrary sample points.
    Brief:
        Composes analytical motion components and dynamic pressure.
    Args:
        reference_horizontal_coordinates_arraylike: Mean x coordinates in m.
        reference_vertical_coordinates_arraylike: Mean z elevations in m.
        time_float: Simulation time in seconds.
        wave_input_obj: Physical wave case.
        wave_properties_obj: Calculated finite-depth wave properties.

    Returns:
        ParticleState containing all instantaneous particle quantities.
    Warnings:
        Kinematics are first-order Airy-wave quantities.
    """
    reference_x_ndarray = convert_to_float_array(
        reference_horizontal_coordinates_arraylike
    )
    reference_z_ndarray = convert_to_float_array(
        reference_vertical_coordinates_arraylike
    )
    motion_components_tuple = calculate_particle_motion_components(
        reference_x_ndarray,
        reference_z_ndarray,
        time_float,
        wave_input_obj,
        wave_properties_obj,
    )
    wave_phase_ndarray = calculate_wave_phase(
        reference_x_ndarray, time_float, wave_properties_obj
    )
    dynamic_pressure_ndarray = calculate_dynamic_pressure(
        reference_z_ndarray,
        np.cos(wave_phase_ndarray),
        wave_input_obj,
        wave_properties_obj,
    )
    return build_particle_state(
        reference_x_ndarray,
        reference_z_ndarray,
        motion_components_tuple,
        dynamic_pressure_ndarray,
    )


def calculate_stokes_drift_velocity(
    reference_vertical_coordinates_arraylike: ArrayLike,
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
) -> NDArray[np.float64]:
    """Calculate the second-order finite-depth Stokes drift velocity profile.

    Brief:
        Replaces the old MATLAB mass-transport expression with the standard
        amplitude-squared finite-depth Stokes-drift profile.

    Args:
        reference_vertical_coordinates_arraylike: Mean z elevations in metres.
        wave_input_obj: Physical wave height and water depth.
        wave_properties_obj: Calculated angular frequency and wave number.

    Returns:
        Mean Stokes drift velocity array in metres per second.

    Warnings:
        This second-order diagnostic is paired with a first-order Airy model.
    """
    reference_vertical_coordinates_ndarray = np.asarray(
        reference_vertical_coordinates_arraylike,
        dtype=np.float64,
    )
    wave_amplitude_float = wave_input_obj.wave_height_float / 2.0
    wave_number_float = wave_properties_obj.wave_number_float
    water_depth_float = wave_input_obj.water_depth_float
    depth_argument_ndarray = wave_number_float * (
        water_depth_float + reference_vertical_coordinates_ndarray
    )
    full_depth_argument_float = wave_number_float * water_depth_float
    depth_transfer_ndarray = calculate_stokes_depth_transfer(
        depth_argument_ndarray, full_depth_argument_float
    )
    return (
        wave_properties_obj.angular_frequency_float
        * wave_number_float
        * wave_amplitude_float**2
        * depth_transfer_ndarray
    )
