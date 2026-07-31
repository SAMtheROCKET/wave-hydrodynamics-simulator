"""Define the pluggable contract shared by every regular-wave theory."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

import numpy as np
from numpy.typing import ArrayLike, NDArray

from wave_hydrodynamics.models import ParticleState, WaveInput, WaveProperties


@runtime_checkable
class WaveTheory(Protocol):
    """Declare the calculation surface every wave-theory adapter must offer.

    Brief:
        Lets callers ask for wave properties and kinematics without knowing
        which underlying theory (Airy, Stokes, cnoidal, ...) is active.

    Warnings:
        This contract intentionally covers only what current call sites need.
        It does not expose theory-internal detail such as orbit geometry or
        harmonic amplitudes, so each theory stays free to structure its own
        internals differently.
    """

    @property
    def theory_name_str(self) -> str:
        """Return the active theory's human-readable display name.

        Brief:
            Lets callers and diagnostics label results without hardcoding a
            specific theory's name.

        Args:
            None.

        Returns:
            Theory display name as a string.

        Warnings:
            None.
        """
        ...

    def calculate_wave_properties(
        self,
        wave_input_obj: WaveInput,
    ) -> WaveProperties:
        """Calculate the complete bulk-property set for one wave case.

        Brief:
            Produces the same WaveProperties shape regardless of theory.

        Args:
            wave_input_obj: Physical input values for one regular wave.

        Returns:
            WaveProperties describing the calculated wave case.

        Warnings:
            Validation of physical inputs is the implementation's
            responsibility.
        """
        ...

    def calculate_free_surface_elevation(
        self,
        horizontal_coordinates_arraylike: ArrayLike,
        time_float: float,
        wave_input_obj: WaveInput,
        wave_properties_obj: WaveProperties,
    ) -> NDArray[np.float64]:
        """Calculate free-surface elevation relative to mean sea level.

        Brief:
            Evaluates the theory's surface profile at given coordinates
            and time.

        Args:
            horizontal_coordinates_arraylike: Horizontal coordinates in
                metres.
            time_float: Simulation time in seconds.
            wave_input_obj: Physical wave input values.
            wave_properties_obj: Calculated wave properties.

        Returns:
            Free-surface elevation array in metres.

        Warnings:
            Implementations may be first-order or higher-order depending
            on the theory.
        """
        ...

    def calculate_particle_state(
        self,
        reference_horizontal_coordinates_arraylike: ArrayLike,
        reference_vertical_coordinates_arraylike: ArrayLike,
        time_float: float,
        wave_input_obj: WaveInput,
        wave_properties_obj: WaveProperties,
    ) -> ParticleState:
        """Calculate phase-correct particle state at arbitrary sample points.

        Brief:
            Returns position, velocity, acceleration, and dynamic pressure
            using whichever theory is active.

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
            Reference coordinates must lie within the theory's valid domain.
        """
        ...
