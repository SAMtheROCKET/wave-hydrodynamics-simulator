"""Solve the linear finite-depth wave dispersion relation robustly."""

from __future__ import annotations

import math

from scipy.optimize import brentq

from wave_hydrodynamics.constants import (
    ROOT_LOWER_WAVE_NUMBER_FLOAT,
    ROOT_MAXIMUM_EXPANSIONS_INT,
    ROOT_UPPER_EXPANSION_FACTOR_FLOAT,
)


def calculate_dispersion_residual(
    wave_number_float: float,
    angular_frequency_float: float,
    water_depth_float: float,
    gravity_acceleration_float: float,
) -> float:
    """Calculate the residual of the finite-depth dispersion equation.

    Brief:
        Evaluates g*k*tanh(k*d) - omega^2 for a candidate wave number.

    Args:
        wave_number_float: Candidate wave number in inverse metres.
        angular_frequency_float: Angular frequency in radians per second.
        water_depth_float: Still-water depth in metres.
        gravity_acceleration_float: Gravitational acceleration in m/s^2.

    Returns:
        Dispersion-equation residual as a float.

    Warnings:
        This residual represents linear Airy wave theory only.
    """
    hyperbolic_term_float = math.tanh(
        wave_number_float * water_depth_float
    )
    return (
        gravity_acceleration_float
        * wave_number_float
        * hyperbolic_term_float
        - angular_frequency_float**2
    )


def find_upper_wave_number_bracket(
    angular_frequency_float: float,
    water_depth_float: float,
    gravity_acceleration_float: float,
) -> float:
    """Expand an upper bracket until the dispersion residual changes sign.

    Brief:
        Starts from a physically scaled wave-number estimate and doubles it
        until the positive side of the root is safely bracketed.

    Args:
        angular_frequency_float: Angular frequency in radians per second.
        water_depth_float: Still-water depth in metres.
        gravity_acceleration_float: Gravitational acceleration in m/s^2.

    Returns:
        Positive upper wave-number bracket in inverse metres.

    Warnings:
        Raises RuntimeError if a bracket is not found after the configured
        maximum number of expansion steps.
    """
    deep_water_wave_number_float = (
        angular_frequency_float**2 / gravity_acceleration_float
    )
    depth_scale_wave_number_float = 1.0 / water_depth_float
    upper_wave_number_float = max(
        deep_water_wave_number_float,
        depth_scale_wave_number_float,
    )
    for _expansion_index_int in range(ROOT_MAXIMUM_EXPANSIONS_INT):
        residual_float = calculate_dispersion_residual(
            upper_wave_number_float,
            angular_frequency_float,
            water_depth_float,
            gravity_acceleration_float,
        )
        if residual_float > 0.0:
            return upper_wave_number_float
        upper_wave_number_float *= ROOT_UPPER_EXPANSION_FACTOR_FLOAT
    raise RuntimeError("Unable to bracket the finite-depth wave number.")


def solve_wave_number(
    angular_frequency_float: float,
    water_depth_float: float,
    gravity_acceleration_float: float,
) -> float:
    """Solve the finite-depth dispersion relation for the positive wave number.

    Brief:
        Uses a bracketed Brent root solve instead of the MATLAB symbolic solve.

    Args:
        angular_frequency_float: Angular frequency in radians per second.
        water_depth_float: Still-water depth in metres.
        gravity_acceleration_float: Gravitational acceleration in m/s^2.

    Returns:
        Positive wave number in inverse metres.

    Warnings:
        The result is valid within the assumptions of linear Airy wave theory.
    """
    upper_wave_number_float = find_upper_wave_number_bracket(
        angular_frequency_float,
        water_depth_float,
        gravity_acceleration_float,
    )
    wave_number_float = brentq(
        calculate_dispersion_residual,
        ROOT_LOWER_WAVE_NUMBER_FLOAT,
        upper_wave_number_float,
        args=(
            angular_frequency_float,
            water_depth_float,
            gravity_acceleration_float,
        ),
    )
    return float(wave_number_float)
