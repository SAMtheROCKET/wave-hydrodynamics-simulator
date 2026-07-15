"""Provide a modular regular-wave hydrodynamics calculation package."""

from wave_hydrodynamics.diagnostics import calculate_theory_diagnostics
from wave_hydrodynamics.grid import create_simulation_grid
from wave_hydrodynamics.kinematics import (
    calculate_free_surface_elevation,
    calculate_particle_state,
    calculate_stokes_drift_velocity,
)
from wave_hydrodynamics.models import WaveInput
from wave_hydrodynamics.properties import calculate_wave_properties

__all__ = [
    "WaveInput",
    "calculate_free_surface_elevation",
    "calculate_particle_state",
    "calculate_stokes_drift_velocity",
    "calculate_theory_diagnostics",
    "calculate_wave_properties",
    "create_simulation_grid",
]
