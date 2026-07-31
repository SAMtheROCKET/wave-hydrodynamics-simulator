"""Evaluate wave cases on an independently reconstructed theory map."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq

from wave_hydrodynamics.models import WaveInput
from wave_hydrodynamics.theories import get_wave_theory

THEORY_MAP_X_MIN_FLOAT: float = 5.0e-4
THEORY_MAP_X_MAX_FLOAT: float = 2.0e-1
THEORY_MAP_Y_MIN_FLOAT: float = 5.0e-5
THEORY_MAP_Y_MAX_FLOAT: float = 5.0e-2
SHALLOW_RELATIVE_DEPTH_LIMIT_FLOAT: float = 1.0 / 20.0
DEEP_RELATIVE_DEPTH_LIMIT_FLOAT: float = 1.0 / 2.0
URSELL_BOUNDARY_FLOAT: float = 26.0
SHALLOW_BREAKING_RATIO_FLOAT: float = 0.78
DEEP_WATER_BREAKING_STEEPNESS_FLOAT: float = 0.14
BREAKING_BLEND_POWER_FLOAT: float = 4.0

LINEAR_STOKES_II_DIGITIZED_POINTS_TUPLE: tuple[
    tuple[float, float], ...
] = (
    (0.00150, 5.0e-5),
    (0.00200, 7.0e-5),
    (0.00300, 1.1e-4),
    (0.00500, 2.0e-4),
    (0.01000, 4.0e-4),
    (0.02000, 7.2e-4),
    (0.05000, 9.8e-4),
    (0.08000, 1.0e-3),
    (0.20000, 1.0e-3),
)

STOKES_III_IV_DIGITIZED_POINTS_TUPLE: tuple[
    tuple[float, float], ...
] = (
    (0.0050, 8.5e-4),
    (0.0080, 1.8e-3),
    (0.0100, 2.6e-3),
    (0.0200, 7.0e-3),
    (0.0350, 1.20e-2),
    (0.0600, 1.52e-2),
    (0.1000, 1.58e-2),
    (0.2000, 1.58e-2),
)


@dataclass(frozen=True, slots=True)
class TheoryMapAssessment:
    """Store chart coordinates and the map interpretation for one wave case."""

    relative_depth_coordinate_float: float
    relative_height_coordinate_float: float
    reference_region_str: str
    is_inside_chart_bool: bool
    current_solver_str: str
    stream_function_overlap_bool: bool


def calculate_theory_map_coordinates(
    wave_input_obj: WaveInput,
) -> tuple[float, float]:
    """Calculate dimensionless coordinates used by the validity map.

    Brief:
        Evaluates d/(g*T^2) and H/(g*T^2) from the user wave case.

    Args:
        wave_input_obj: Physical wave input values.

    Returns:
        Tuple containing horizontal and vertical map coordinates.

    Warnings:
        The map is an applicability aid and not a universal design criterion.
    """
    gravity_period_scale_float = (
        wave_input_obj.gravity_acceleration_float
        * wave_input_obj.wave_period_float**2
    )
    return (
        wave_input_obj.water_depth_float / gravity_period_scale_float,
        wave_input_obj.wave_height_float / gravity_period_scale_float,
    )


def calculate_chart_x_from_relative_depth(
    relative_depth_float: float,
) -> float:
    """Convert d/L into the map coordinate d/(g*T^2).

    Brief:
        Uses the exact linear dispersion identity in nondimensional form.

    Args:
        relative_depth_float: Water depth divided by wavelength, d/L.

    Returns:
        Dimensionless horizontal map coordinate d/(g*T^2).

    Warnings:
        The conversion uses the linear dispersion relation.
    """
    wave_depth_parameter_float = 2.0 * math.pi * relative_depth_float
    return (
        wave_depth_parameter_float
        * math.tanh(wave_depth_parameter_float)
        / (4.0 * math.pi**2)
    )


def solve_wave_depth_parameter(
    horizontal_coordinate_float: float,
) -> float:
    """Solve the nondimensional dispersion relation for k*d.

    Brief:
        Finds mu = k*d from mu*tanh(mu) = 4*pi^2*d/(g*T^2).

    Args:
        horizontal_coordinate_float: Dimensionless d/(g*T^2) coordinate.

    Returns:
        Positive nondimensional wave-depth parameter k*d.

    Warnings:
        The relation is based on first-order linear dispersion.
    """
    target_float = 4.0 * math.pi**2 * horizontal_coordinate_float
    return float(
        brentq(
            lambda wave_depth_parameter_float: (
                wave_depth_parameter_float
                * math.tanh(wave_depth_parameter_float)
                - target_float
            ),
            1.0e-10,
            100.0,
        )
    )


def calculate_ursell_boundary_height(
    horizontal_coordinate_float: float,
    ursell_number_float: float = URSELL_BOUNDARY_FLOAT,
) -> float:
    """Calculate the H*L^2/d^3 boundary in map coordinates.

    Brief:
        Converts a constant Ursell-style criterion into H/(g*T^2).

    Args:
        horizontal_coordinate_float: Dimensionless d/(g*T^2) coordinate.
        ursell_number_float: Constant H*L^2/d^3 boundary value.

    Returns:
        Dimensionless vertical coordinate H/(g*T^2).

    Warnings:
        Wavelength conversion uses the linear dispersion relation.
    """
    wave_depth_parameter_float = solve_wave_depth_parameter(
        horizontal_coordinate_float
    )
    relative_depth_float = wave_depth_parameter_float / (2.0 * math.pi)
    return (
        ursell_number_float
        * horizontal_coordinate_float
        * relative_depth_float**2
    )


def calculate_breaking_envelope_height(
    horizontal_coordinate_float: float,
) -> float:
    """Reconstruct a smooth finite-depth breaking envelope.

    Brief:
        Blends the labelled H/d=0.78 shallow limit with H0/L0=0.14.

    Args:
        horizontal_coordinate_float: Dimensionless d/(g*T^2) coordinate.

    Returns:
        Reconstructed breaking-limit H/(g*T^2) coordinate.

    Warnings:
        This is an original smooth reconstruction, not an exact source curve.
    """
    shallow_limit_float = (
        SHALLOW_BREAKING_RATIO_FLOAT * horizontal_coordinate_float
    )
    deep_limit_float = (
        DEEP_WATER_BREAKING_STEEPNESS_FLOAT / (2.0 * math.pi)
    )
    blend_power_float = BREAKING_BLEND_POWER_FLOAT
    return float(
        (
            shallow_limit_float ** (-blend_power_float)
            + deep_limit_float ** (-blend_power_float)
        )
        ** (-1.0 / blend_power_float)
    )


def interpolate_digitized_boundary(
    horizontal_coordinate_float: float,
    boundary_points_tuple: tuple[tuple[float, float], ...],
) -> float:
    """Interpolate independently digitized points in log-log space.

    Brief:
        Reconstructs source-figure boundaries without bundling the source scan.

    Args:
        horizontal_coordinate_float: Dimensionless map x coordinate.
        boundary_points_tuple: Ordered independently digitized x-y points.

    Returns:
        Positive interpolated H/(g*T^2) boundary coordinate.

    Warnings:
        Values outside the data range use the nearest endpoint value.
    """
    x_values_ndarray = np.log10(
        np.asarray(
            [point_tuple[0] for point_tuple in boundary_points_tuple],
            dtype=np.float64,
        )
    )
    y_values_ndarray = np.log10(
        np.asarray(
            [point_tuple[1] for point_tuple in boundary_points_tuple],
            dtype=np.float64,
        )
    )
    log_x_float = math.log10(horizontal_coordinate_float)
    log_y_float = float(
        np.interp(log_x_float, x_values_ndarray, y_values_ndarray)
    )
    return float(10.0**log_y_float)


def calculate_theory_region_boundaries(
    horizontal_coordinate_float: float,
) -> tuple[float, float, float, float]:
    """Calculate the principal reconstructed theory-region boundaries.

    Brief:
        Combines digitized curves with equation-derived source boundaries.

    Args:
        horizontal_coordinate_float: Dimensionless d/(g*T^2) coordinate.

    Returns:
        Linear, Stokes-II, Stokes-III, and breaking upper boundaries.

    Warnings:
        The map is a reconstructed applicability guide, not a design standard.
    """
    breaking_height_float = calculate_breaking_envelope_height(
        horizontal_coordinate_float
    )
    return (
        interpolate_digitized_boundary(
            horizontal_coordinate_float,
            LINEAR_STOKES_II_DIGITIZED_POINTS_TUPLE,
        ),
        0.25 * breaking_height_float,
        interpolate_digitized_boundary(
            horizontal_coordinate_float,
            STOKES_III_IV_DIGITIZED_POINTS_TUPLE,
        ),
        breaking_height_float,
    )


def classify_reference_theory_region(
    horizontal_coordinate_float: float,
    vertical_coordinate_float: float,
) -> str:
    """Classify the current point on the reconstructed applicability map.

    Brief:
        Interprets the point using reconstructed nonbreaking region boundaries.

    Args:
        horizontal_coordinate_float: Dimensionless d/(g*T^2) coordinate.
        vertical_coordinate_float: Dimensionless H/(g*T^2) coordinate.

    Returns:
        Human-readable approximate reference-region label.

    Warnings:
        The returned label does not switch the V1.0 Airy solver.
    """
    boundaries_tuple = calculate_theory_region_boundaries(
        horizontal_coordinate_float
    )
    shallow_limit_float = calculate_chart_x_from_relative_depth(
        SHALLOW_RELATIVE_DEPTH_LIMIT_FLOAT
    )
    ursell_height_float = calculate_ursell_boundary_height(
        horizontal_coordinate_float
    )
    if vertical_coordinate_float >= boundaries_tuple[3]:
        return "AT / ABOVE RECONSTRUCTED BREAKING LIMIT"
    if (
        horizontal_coordinate_float <= shallow_limit_float
        and vertical_coordinate_float >= ursell_height_float
    ):
        return "CNOIDAL-THEORY REGION"
    if vertical_coordinate_float <= boundaries_tuple[0]:
        return "LINEAR (AIRY) THEORY REGION"
    if vertical_coordinate_float <= boundaries_tuple[1]:
        return "STOKES 2ND-ORDER REGION"
    if vertical_coordinate_float <= boundaries_tuple[2]:
        return "STOKES 3RD-ORDER REGION"
    return "STOKES 4TH-ORDER REGION"


def assess_theory_map_position(
    wave_input_obj: WaveInput,
    current_solver_name_str: str | None = None,
) -> TheoryMapAssessment:
    """Build a complete reconstructed-map assessment for one wave case.

    Brief:
        Combines coordinates, chart bounds, region label, and overlap status.

    Args:
        wave_input_obj: Physical wave input values.
        current_solver_name_str: Active solver display name, defaulting to
            the registered wave theory's name.

    Returns:
        TheoryMapAssessment describing the current map position.

    Warnings:
        The mapped region does not automatically switch the active solver.
    """
    solver_name_str = (
        current_solver_name_str or get_wave_theory().theory_name_str
    )
    coordinates_tuple = calculate_theory_map_coordinates(wave_input_obj)
    boundaries_tuple = calculate_theory_region_boundaries(coordinates_tuple[0])
    inside_chart_bool = (
        THEORY_MAP_X_MIN_FLOAT <= coordinates_tuple[0]
        <= THEORY_MAP_X_MAX_FLOAT
        and THEORY_MAP_Y_MIN_FLOAT <= coordinates_tuple[1]
        <= THEORY_MAP_Y_MAX_FLOAT
    )
    stream_overlap_bool = (
        boundaries_tuple[1]
        <= coordinates_tuple[1]
        <= boundaries_tuple[3]
    )
    return TheoryMapAssessment(
        relative_depth_coordinate_float=coordinates_tuple[0],
        relative_height_coordinate_float=coordinates_tuple[1],
        reference_region_str=classify_reference_theory_region(
            coordinates_tuple[0],
            coordinates_tuple[1],
        ),
        is_inside_chart_bool=inside_chart_bool,
        current_solver_str=solver_name_str,
        stream_function_overlap_bool=stream_overlap_bool,
    )
