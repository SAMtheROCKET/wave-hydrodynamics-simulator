"""Define typed data models for wave inputs, results, and simulation data."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, slots=True)
class WaveInput:
    """Store the physical inputs that define one regular wave case."""

    water_depth_float: float
    wave_height_float: float
    wave_period_float: float
    gravity_acceleration_float: float
    water_density_float: float


@dataclass(frozen=True, slots=True)
class LocalWaveState:
    """Store local dispersion, celerity, and depth-regime properties."""

    deep_water_wavelength_float: float
    wavelength_float: float
    relative_depth_float: float
    water_depth_regime_str: str
    angular_frequency_float: float
    wave_number_float: float
    phase_celerity_float: float
    deep_water_celerity_float: float
    group_velocity_factor_float: float
    group_celerity_float: float


@dataclass(frozen=True, slots=True)
class WaveEnergyState:
    """Store mean wave-energy components and energy flux."""

    potential_energy_density_float: float
    kinetic_energy_density_float: float
    total_energy_density_float: float
    energy_flux_float: float


@dataclass(frozen=True, slots=True)
class ShoalingState:
    """Store equivalent deep-water quantities derived by flux conservation."""

    shoaling_coefficient_float: float
    deep_water_wave_height_float: float
    deep_water_energy_state_obj: WaveEnergyState


@dataclass(frozen=True, slots=True)
class WaveProperties:
    """Store calculated finite-depth and equivalent deep-water properties."""

    deep_water_wavelength_float: float
    wavelength_float: float
    relative_depth_float: float
    water_depth_regime_str: str
    angular_frequency_float: float
    wave_number_float: float
    phase_celerity_float: float
    deep_water_celerity_float: float
    group_velocity_factor_float: float
    group_celerity_float: float
    potential_energy_density_float: float
    kinetic_energy_density_float: float
    total_energy_density_float: float
    energy_flux_float: float
    shoaling_coefficient_float: float
    deep_water_wave_height_float: float
    deep_water_potential_energy_density_float: float
    deep_water_kinetic_energy_density_float: float
    deep_water_total_energy_density_float: float
    deep_water_energy_flux_float: float


@dataclass(frozen=True, slots=True)
class TheoryDiagnostics:
    """Store nonlinearity, breaking, and model-applicability diagnostics."""

    wave_steepness_float: float
    relative_wave_height_float: float
    ursell_number_float: float
    miche_breaking_height_float: float
    depth_limited_breaking_height_float: float
    limiting_breaking_height_float: float
    breaking_height_ratio_float: float
    applicability_status_str: str
    applicability_message_str: str


@dataclass(frozen=True, slots=True)
class ParticleState:
    """Store instantaneous first-order particle kinematics at sample points."""

    horizontal_position_ndarray: NDArray[np.float64]
    vertical_position_ndarray: NDArray[np.float64]
    horizontal_velocity_ndarray: NDArray[np.float64]
    vertical_velocity_ndarray: NDArray[np.float64]
    horizontal_acceleration_ndarray: NDArray[np.float64]
    vertical_acceleration_ndarray: NDArray[np.float64]
    dynamic_pressure_ndarray: NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class ParticleOrbitGeometry:
    """Store the horizontal and vertical semi-axes of particle orbits."""

    horizontal_semi_axis_ndarray: NDArray[np.float64]
    vertical_semi_axis_ndarray: NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class SimulationGrid:
    """Store spatial and temporal coordinates used by the animation."""

    horizontal_coordinates_ndarray: NDArray[np.float64]
    time_coordinates_ndarray: NDArray[np.float64]
    particle_reference_x_ndarray: NDArray[np.float64]
    particle_reference_z_ndarray: NDArray[np.float64]
