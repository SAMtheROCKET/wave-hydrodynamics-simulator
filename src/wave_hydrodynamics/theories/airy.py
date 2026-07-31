"""Adapt the frozen V1.0 Airy wave theory to the pluggable interface."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike, NDArray

from wave_hydrodynamics.kinematics import (
    calculate_free_surface_elevation,
    calculate_particle_state,
)
from wave_hydrodynamics.models import ParticleState, WaveInput, WaveProperties
from wave_hydrodynamics.properties import calculate_wave_properties

AIRY_THEORY_NAME_STR: str = "AIRY / LINEAR WAVE THEORY"


@dataclass(frozen=True, slots=True)
class AiryWaveTheory:
    """Expose the frozen first-order Airy wave theory through WaveTheory.

    Brief:
        Delegates every calculation to the existing, validated Airy
        modules without duplicating any physics.

    Warnings:
        This adapter must not reimplement calculations; it only forwards
        to properties.py/kinematics.py so V1.0 numbers stay bit-identical.
    """

    theory_name_str: str = AIRY_THEORY_NAME_STR

    def calculate_wave_properties(
        self,
        wave_input_obj: WaveInput,
    ) -> WaveProperties:
        """Calculate bulk Airy wave properties for one wave case.

        Brief:
            Forwards directly to properties.calculate_wave_properties.

        Args:
            wave_input_obj: Physical input values for one regular wave.

        Returns:
            WaveProperties containing local and deep-water quantities.

        Warnings:
            None.
        """
        return calculate_wave_properties(wave_input_obj)

    def calculate_free_surface_elevation(
        self,
        horizontal_coordinates_arraylike: ArrayLike,
        time_float: float,
        wave_input_obj: WaveInput,
        wave_properties_obj: WaveProperties,
    ) -> NDArray[np.float64]:
        """Calculate first-order free-surface elevation.

        Brief:
            Forwards directly to kinematics.calculate_free_surface_elevation.

        Args:
            horizontal_coordinates_arraylike: Horizontal coordinates in
                metres.
            time_float: Simulation time in seconds.
            wave_input_obj: Physical wave input values.
            wave_properties_obj: Calculated wave properties.

        Returns:
            Free-surface elevation array in metres.

        Warnings:
            None.
        """
        return calculate_free_surface_elevation(
            horizontal_coordinates_arraylike,
            time_float,
            wave_input_obj,
            wave_properties_obj,
        )

    def calculate_particle_state(
        self,
        reference_horizontal_coordinates_arraylike: ArrayLike,
        reference_vertical_coordinates_arraylike: ArrayLike,
        time_float: float,
        wave_input_obj: WaveInput,
        wave_properties_obj: WaveProperties,
    ) -> ParticleState:
        """Calculate first-order Airy particle state at sample points.

        Brief:
            Forwards directly to kinematics.calculate_particle_state.

        Args:
            reference_horizontal_coordinates_arraylike: Mean x coordinates
                in metres.
            reference_vertical_coordinates_arraylike: Mean z elevations in
                metres.
            time_float: Simulation time in seconds.
            wave_input_obj: Physical wave case.
            wave_properties_obj: Calculated wave properties.

        Returns:
            ParticleState containing all instantaneous particle quantities.

        Warnings:
            None.
        """
        return calculate_particle_state(
            reference_horizontal_coordinates_arraylike,
            reference_vertical_coordinates_arraylike,
            time_float,
            wave_input_obj,
            wave_properties_obj,
        )
