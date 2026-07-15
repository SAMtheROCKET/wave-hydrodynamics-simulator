"""Evaluate engineering diagnostics for linear-wave model applicability."""

from __future__ import annotations

import math

from wave_hydrodynamics.constants import (
    DEPTH_LIMITED_BREAKING_COEFFICIENT_FLOAT,
    MICHE_BREAKING_COEFFICIENT_FLOAT,
)
from wave_hydrodynamics.models import (
    TheoryDiagnostics,
    WaveInput,
    WaveProperties,
)


def calculate_ursell_number(
    wave_height_float: float,
    wavelength_float: float,
    water_depth_float: float,
) -> float:
    """Calculate the Ursell number as a shallow-water nonlinearity indicator.

    Brief:
        Evaluates H*L^2/d^3 using the local finite-depth wavelength.

    Args:
        wave_height_float: Wave height in metres.
        wavelength_float: Local wavelength in metres.
        water_depth_float: Still-water depth in metres.

    Returns:
        Dimensionless Ursell number.

    Warnings:
        Published conventions and thresholds vary; treat this as a diagnostic,
        not as a universal theory-selection boundary.
    """
    return (
        wave_height_float
        * wavelength_float**2
        / water_depth_float**3
    )


def calculate_limiting_breaking_heights(
    wave_properties_obj: WaveProperties,
    water_depth_float: float,
) -> tuple[float, float, float]:
    """Estimate Miche and depth-limited regular-wave breaking heights.

    Brief:
        Calculates two common engineering limits and returns the lower value as
        a conservative local screening threshold.

    Args:
        wave_properties_obj: Calculated regular-wave bulk properties.
        water_depth_float: Still-water depth in metres.

    Returns:
        Miche limit, depth limit, and conservative limiting height in metres.

    Warnings:
        Breaking is a nonlinear process; these formulas are screening criteria,
        not a replacement for a dedicated breaking model.
    """
    relative_wave_number_float = (
        wave_properties_obj.wave_number_float * water_depth_float
    )
    miche_breaking_height_float = (
        MICHE_BREAKING_COEFFICIENT_FLOAT
        * wave_properties_obj.wavelength_float
        * math.tanh(relative_wave_number_float)
    )
    depth_limited_breaking_height_float = (
        DEPTH_LIMITED_BREAKING_COEFFICIENT_FLOAT * water_depth_float
    )
    limiting_breaking_height_float = min(
        miche_breaking_height_float,
        depth_limited_breaking_height_float,
    )
    return (
        miche_breaking_height_float,
        depth_limited_breaking_height_float,
        limiting_breaking_height_float,
    )


def assess_linear_theory_applicability(
    wave_steepness_float: float,
    ursell_number_float: float,
    breaking_height_ratio_float: float,
) -> tuple[str, str]:
    """Assign a transparent advisory status for the Airy-theory calculation.

    Brief:
        Combines breaking proximity, steepness, and Ursell number into a simple
        screening message without pretending to be a universal classifier.

    Args:
        wave_steepness_float: Ratio of wave height to local wavelength.
        ursell_number_float: Dimensionless Ursell number.
        breaking_height_ratio_float: Ratio of wave height to screening limit.

    Returns:
        Tuple containing a status string and an explanatory message.

    Warnings:
        Thresholds are conservative software advisories and should not replace
        project-specific theory-selection or laboratory guidance.
    """
    if breaking_height_ratio_float >= 1.0:
        return (
            "OUTSIDE LINEAR MODEL RANGE",
            "The wave reaches or exceeds the local breaking-screening limit.",
        )
    if ursell_number_float > 26.0:
        return (
            "NONLINEAR SHALLOW-WATER EFFECTS LIKELY",
            "The Ursell number is high; cnoidal or another nonlinear model "
            "may be more appropriate.",
        )
    if wave_steepness_float > 0.05:
        return (
            "FINITE-AMPLITUDE EFFECTS MAY MATTER",
            "Wave steepness is high for a purely first-order description.",
        )
    return (
        "AIRY THEORY SCREENING ACCEPTABLE",
        "No configured screening criterion indicates an immediate violation.",
    )


def calculate_theory_diagnostics(
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
) -> TheoryDiagnostics:
    """Calculate nonlinearity, breaking, and Airy-theory screening diagnostics.

    Brief:
        Adds engineering warnings that were absent from the MATLAB GUI.

    Args:
        wave_input_obj: Physical regular-wave input case.
        wave_properties_obj: Calculated bulk wave properties.

    Returns:
        TheoryDiagnostics object containing all screening indicators.

    Warnings:
        Diagnostics are advisory and do not establish design-code compliance.
    """
    wave_height_float = wave_input_obj.wave_height_float
    water_depth_float = wave_input_obj.water_depth_float
    wavelength_float = wave_properties_obj.wavelength_float
    wave_steepness_float = wave_height_float / wavelength_float
    relative_wave_height_float = wave_height_float / water_depth_float
    ursell_number_float = calculate_ursell_number(
        wave_height_float, wavelength_float, water_depth_float
    )
    breaking_heights_tuple = calculate_limiting_breaking_heights(
        wave_properties_obj,
        water_depth_float,
    )
    breaking_height_ratio_float = (
        wave_height_float / breaking_heights_tuple[2]
    )
    applicability_tuple = assess_linear_theory_applicability(
        wave_steepness_float,
        ursell_number_float,
        breaking_height_ratio_float,
    )
    return TheoryDiagnostics(
        wave_steepness_float=wave_steepness_float,
        relative_wave_height_float=relative_wave_height_float,
        ursell_number_float=ursell_number_float,
        miche_breaking_height_float=breaking_heights_tuple[0],
        depth_limited_breaking_height_float=breaking_heights_tuple[1],
        limiting_breaking_height_float=breaking_heights_tuple[2],
        breaking_height_ratio_float=breaking_height_ratio_float,
        applicability_status_str=applicability_tuple[0],
        applicability_message_str=applicability_tuple[1],
    )
