"""Calculate bulk regular-wave properties from validated physical inputs."""

from __future__ import annotations

import math
from dataclasses import asdict

from wave_hydrodynamics.constants import (
    DEEP_WATER_RELATIVE_DEPTH_LIMIT_FLOAT,
    SHALLOW_WATER_RELATIVE_DEPTH_LIMIT_FLOAT,
    TWO_PI_FLOAT,
)
from wave_hydrodynamics.dispersion import solve_wave_number
from wave_hydrodynamics.models import (
    LocalWaveState,
    ShoalingState,
    WaveEnergyState,
    WaveInput,
    WaveProperties,
)
from wave_hydrodynamics.validation import validate_wave_input


def classify_water_depth(relative_depth_float: float) -> str:
    """Classify shallow, intermediate, or deep water from relative depth.

    Brief:
        Applies the conventional d/L thresholds used by the original MATLAB
        program while returning a reusable descriptive string.

    Args:
        relative_depth_float: Ratio of water depth to local wavelength.

    Returns:
        Water-depth regime as a string.

    Warnings:
        Regime boundaries are conventional approximations, not discontinuities
        in the underlying wave physics.
    """
    if relative_depth_float < SHALLOW_WATER_RELATIVE_DEPTH_LIMIT_FLOAT:
        return "SHALLOW WATER"
    if relative_depth_float > DEEP_WATER_RELATIVE_DEPTH_LIMIT_FLOAT:
        return "DEEP WATER"
    return "INTERMEDIATE WATER"


def calculate_group_velocity_factor(
    wave_number_float: float,
    water_depth_float: float,
) -> float:
    """Calculate the finite-depth ratio between group and phase celerity.

    Brief:
        Evaluates n = 0.5 * [1 + 2kd / sinh(2kd)].

    Args:
        wave_number_float: Local wave number in inverse metres.
        water_depth_float: Still-water depth in metres.

    Returns:
        Dimensionless group-velocity factor.

    Warnings:
        Very large 2kd values are handled by the asymptotic deep-water limit.
    """
    doubled_relative_depth_float = (
        2.0 * wave_number_float * water_depth_float
    )
    if doubled_relative_depth_float > 700.0:
        return 0.5
    correction_float = doubled_relative_depth_float / math.sinh(
        doubled_relative_depth_float
    )
    return 0.5 * (1.0 + correction_float)


def calculate_wave_energy_state(
    wave_height_float: float,
    water_density_float: float,
    gravity_acceleration_float: float,
    group_celerity_float: float,
) -> WaveEnergyState:
    """Calculate mean Airy-wave energy components and energy flux.

    Brief:
        Uses equipartition of mean potential and kinetic energy and multiplies
        total energy density by group celerity to obtain energy flux.

    Args:
        wave_height_float: Wave height in metres.
        water_density_float: Water density in kilograms per cubic metre.
        gravity_acceleration_float: Gravitational acceleration in m/s^2.
        group_celerity_float: Group celerity in metres per second.

    Returns:
        WaveEnergyState containing energy densities and flux.

    Warnings:
        Quantities are period-averaged values from linear wave theory.
    """
    amplitude_float = wave_height_float / 2.0
    component_energy_float = (
        water_density_float
        * gravity_acceleration_float
        * amplitude_float**2
        / 4.0
    )
    total_energy_float = 2.0 * component_energy_float
    energy_flux_float = total_energy_float * group_celerity_float
    return WaveEnergyState(
        potential_energy_density_float=component_energy_float,
        kinetic_energy_density_float=component_energy_float,
        total_energy_density_float=total_energy_float,
        energy_flux_float=energy_flux_float,
    )


def calculate_local_wave_state(wave_input_obj: WaveInput) -> LocalWaveState:
    """Calculate finite-depth dispersion, celerity, and regime properties.

    Brief:
        Converts wave period and depth into the reusable local wave state.

    Args:
        wave_input_obj: Validated physical input values for one regular wave.

    Returns:
        LocalWaveState containing dispersion and celerity quantities.

    Warnings:
        The calculation follows first-order finite-depth Airy wave theory.
    """
    angular_frequency_float = TWO_PI_FLOAT / wave_input_obj.wave_period_float
    deep_water_wavelength_float = (
        wave_input_obj.gravity_acceleration_float
        * wave_input_obj.wave_period_float**2
        / TWO_PI_FLOAT
    )
    wave_number_float = solve_wave_number(
        angular_frequency_float,
        wave_input_obj.water_depth_float,
        wave_input_obj.gravity_acceleration_float,
    )
    wavelength_float = TWO_PI_FLOAT / wave_number_float
    relative_depth_float = wave_input_obj.water_depth_float / wavelength_float
    phase_celerity_float = wavelength_float / wave_input_obj.wave_period_float
    deep_water_celerity_float = (
        deep_water_wavelength_float / wave_input_obj.wave_period_float
    )
    group_velocity_factor_float = calculate_group_velocity_factor(
        wave_number_float,
        wave_input_obj.water_depth_float,
    )
    return LocalWaveState(
        deep_water_wavelength_float=deep_water_wavelength_float,
        wavelength_float=wavelength_float,
        relative_depth_float=relative_depth_float,
        water_depth_regime_str=classify_water_depth(relative_depth_float),
        angular_frequency_float=angular_frequency_float,
        wave_number_float=wave_number_float,
        phase_celerity_float=phase_celerity_float,
        deep_water_celerity_float=deep_water_celerity_float,
        group_velocity_factor_float=group_velocity_factor_float,
        group_celerity_float=(
            group_velocity_factor_float * phase_celerity_float
        ),
    )


def calculate_shoaling_state(
    wave_input_obj: WaveInput,
    local_wave_state_obj: LocalWaveState,
) -> ShoalingState:
    """Calculate equivalent deep-water wave height and energy state.

    Brief:
        Applies idealized energy-flux conservation to obtain deep-water data.

    Args:
        wave_input_obj: Physical local wave case.
        local_wave_state_obj: Calculated local dispersion and celerity state.

    Returns:
        ShoalingState containing coefficient, deep-water height, and energy.

    Warnings:
        Dissipation, reflection, currents, and breaking are omitted.
    """
    shoaling_coefficient_float = math.sqrt(
        local_wave_state_obj.deep_water_celerity_float
        / (2.0 * local_wave_state_obj.group_celerity_float)
    )
    deep_water_wave_height_float = (
        wave_input_obj.wave_height_float / shoaling_coefficient_float
    )
    deep_water_group_celerity_float = (
        local_wave_state_obj.deep_water_celerity_float / 2.0
    )
    deep_water_energy_state_obj = calculate_wave_energy_state(
        deep_water_wave_height_float,
        wave_input_obj.water_density_float,
        wave_input_obj.gravity_acceleration_float,
        deep_water_group_celerity_float,
    )
    return ShoalingState(
        shoaling_coefficient_float=shoaling_coefficient_float,
        deep_water_wave_height_float=deep_water_wave_height_float,
        deep_water_energy_state_obj=deep_water_energy_state_obj,
    )


def build_wave_properties(
    local_wave_state_obj: LocalWaveState,
    local_energy_state_obj: WaveEnergyState,
    shoaling_state_obj: ShoalingState,
) -> WaveProperties:
    """Combine local, energy, and shoaling states into the public result model.

    Brief:
        Maps focused intermediate models into one complete immutable result.

    Args:
        local_wave_state_obj: Local dispersion and celerity properties.
        local_energy_state_obj: Local mean energy and energy flux.
        shoaling_state_obj: Equivalent deep-water shoaling quantities.

    Returns:
        Complete WaveProperties result object.

    Warnings:
        This function performs data composition rather than new physics.
    """
    deep_energy_state_obj = shoaling_state_obj.deep_water_energy_state_obj
    shoaling_coefficient_float = shoaling_state_obj.shoaling_coefficient_float
    return WaveProperties(
        **asdict(local_wave_state_obj),
        potential_energy_density_float=(
            local_energy_state_obj.potential_energy_density_float
        ),
        kinetic_energy_density_float=(
            local_energy_state_obj.kinetic_energy_density_float
        ),
        total_energy_density_float=(
            local_energy_state_obj.total_energy_density_float
        ),
        energy_flux_float=local_energy_state_obj.energy_flux_float,
        shoaling_coefficient_float=shoaling_coefficient_float,
        deep_water_wave_height_float=(
            shoaling_state_obj.deep_water_wave_height_float
        ),
        deep_water_potential_energy_density_float=(
            deep_energy_state_obj.potential_energy_density_float
        ),
        deep_water_kinetic_energy_density_float=(
            deep_energy_state_obj.kinetic_energy_density_float
        ),
        deep_water_total_energy_density_float=(
            deep_energy_state_obj.total_energy_density_float
        ),
        deep_water_energy_flux_float=deep_energy_state_obj.energy_flux_float,
    )


def calculate_wave_properties(wave_input_obj: WaveInput) -> WaveProperties:
    """Calculate the complete bulk-property set translated from MATLAB.

    Brief:
        Composes validated dispersion, energy, and shoaling calculations.

    Args:
        wave_input_obj: Physical input values for one regular wave.

    Returns:
        WaveProperties containing local and equivalent deep-water quantities.

    Warnings:
        Deep-water values assume idealized energy-flux conservation.
    """
    validate_wave_input(wave_input_obj)
    local_wave_state_obj = calculate_local_wave_state(wave_input_obj)
    local_energy_state_obj = calculate_wave_energy_state(
        wave_input_obj.wave_height_float,
        wave_input_obj.water_density_float,
        wave_input_obj.gravity_acceleration_float,
        local_wave_state_obj.group_celerity_float,
    )
    shoaling_state_obj = calculate_shoaling_state(
        wave_input_obj,
        local_wave_state_obj,
    )
    return build_wave_properties(
        local_wave_state_obj,
        local_energy_state_obj,
        shoaling_state_obj,
    )
