"""Define the engineering wave-base convention used by visualizations."""

from __future__ import annotations

from wave_hydrodynamics.models import WaveInput, WaveProperties


def calculate_wave_base_depth(wavelength_float: float) -> float:
    """Calculate the conventional deep-water wave-base depth below MSL.

    Brief:
        Returns L/2, the depth below mean sea level where linear-wave orbital
        motion is commonly treated as practically negligible in engineering.

    Args:
        wavelength_float: Local wavelength in metres.

    Returns:
        Positive wave-base depth below mean sea level in metres.

    Warnings:
        Airy-wave motion is not mathematically zero at L/2; this is an
        engineering convention based on strong exponential decay with depth.
    """
    if wavelength_float <= 0.0:
        raise ValueError("Wavelength must be greater than zero.")
    return wavelength_float / 2.0


def calculate_visualized_particle_depth(
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
) -> float:
    """Calculate the deepest particle elevation visualized by the dashboard.

    Brief:
        Uses the seabed in finite depth and the conventional L/2 wave base
        when the physical seabed lies deeper than that engineering threshold.

    Args:
        wave_input_obj: Physical water-depth input for the wave case.
        wave_properties_obj: Calculated local wavelength and wave properties.

    Returns:
        Positive depth below MSL used for particle-orbit visualization.

    Warnings:
        This limits only the visualization. Core Airy kinematics remain
        available at every valid elevation from MSL to the physical seabed.
    """
    wave_base_depth_float = calculate_wave_base_depth(
        wave_properties_obj.wavelength_float
    )
    return min(
        wave_input_obj.water_depth_float,
        wave_base_depth_float,
    )
