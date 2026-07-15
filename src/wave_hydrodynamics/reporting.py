"""Format calculated wave results for clear command-line presentation."""

from __future__ import annotations

from wave_hydrodynamics.models import (
    TheoryDiagnostics,
    WaveInput,
    WaveProperties,
)


def format_value(label_str: str, value_float: float, unit_str: str) -> str:
    """Format one labelled floating-point result with a physical unit.

    Brief:
        Centralizes numerical display precision for the command-line report.

    Args:
        label_str: Human-readable quantity name.
        value_float: Numerical quantity to format.
        unit_str: Physical unit string, or '-' for dimensionless quantities.

    Returns:
        One aligned report line as a string.

    Warnings:
        Formatting does not alter the underlying stored numerical precision.
    """
    return f"{label_str:<39} {value_float:>14.6f} {unit_str}"


def build_input_report_lines(wave_input_obj: WaveInput) -> list[str]:
    """Build report lines for the physical input values.

    Brief:
        Separates input formatting from result and diagnostic formatting.

    Args:
        wave_input_obj: Physical regular-wave input case.

    Returns:
        List of formatted input report lines.

    Warnings:
        None.
    """
    return [
        format_value("Water depth", wave_input_obj.water_depth_float, "m"),
        format_value("Wave height", wave_input_obj.wave_height_float, "m"),
        format_value("Wave period", wave_input_obj.wave_period_float, "s"),
    ]


def build_dispersion_report_lines(
    wave_properties_obj: WaveProperties,
) -> list[str]:
    """Build report lines for wavelength, depth regime, and frequency.

    Brief:
        Formats the primary finite-depth dispersion quantities.

    Args:
        wave_properties_obj: Calculated local and deep-water properties.

    Returns:
        List of formatted dispersion report lines.

    Warnings:
        None.
    """
    return [
        f"{'Water-depth regime':<39} "
        f"{wave_properties_obj.water_depth_regime_str}",
        format_value(
            "Finite-depth wavelength",
            wave_properties_obj.wavelength_float,
            "m",
        ),
        format_value(
            "Deep-water wavelength",
            wave_properties_obj.deep_water_wavelength_float,
            "m",
        ),
        format_value(
            "Relative depth, d/L",
            wave_properties_obj.relative_depth_float,
            "-",
        ),
        format_value(
            "Angular frequency",
            wave_properties_obj.angular_frequency_float,
            "rad/s",
        ),
        format_value(
            "Wave number",
            wave_properties_obj.wave_number_float,
            "1/m",
        ),
    ]


def build_celerity_report_lines(
    wave_properties_obj: WaveProperties,
) -> list[str]:
    """Build report lines for phase, group, and group-factor celerities.

    Brief:
        Separates propagation-speed outputs from dispersion formatting.

    Args:
        wave_properties_obj: Calculated local and deep-water properties.

    Returns:
        List of formatted celerity report lines.

    Warnings:
        None.
    """
    return [
        format_value(
            "Phase celerity",
            wave_properties_obj.phase_celerity_float,
            "m/s",
        ),
        format_value(
            "Group celerity",
            wave_properties_obj.group_celerity_float,
            "m/s",
        ),
        format_value(
            "Group velocity factor, n",
            wave_properties_obj.group_velocity_factor_float,
            "-",
        ),
    ]

def build_energy_report_lines(
    wave_properties_obj: WaveProperties,
) -> list[str]:
    """Build report lines for wave energy, flux, and shoaling results.

    Brief:
        Formats corrected energy units and equivalent deep-water quantities.

    Args:
        wave_properties_obj: Calculated local and deep-water properties.

    Returns:
        List of formatted energy and shoaling report lines.

    Warnings:
        Equivalent deep-water values assume idealized flux conservation.
    """
    return [
        format_value(
            "Total mean wave energy density",
            wave_properties_obj.total_energy_density_float,
            "J/m^2",
        ),
        format_value(
            "Wave energy flux",
            wave_properties_obj.energy_flux_float,
            "W/m",
        ),
        format_value(
            "Shoaling coefficient",
            wave_properties_obj.shoaling_coefficient_float,
            "-",
        ),
        format_value(
            "Equivalent deep-water wave height",
            wave_properties_obj.deep_water_wave_height_float,
            "m",
        ),
        format_value(
            "Equivalent deep-water energy flux",
            wave_properties_obj.deep_water_energy_flux_float,
            "W/m",
        ),
    ]


def build_diagnostic_report_lines(
    theory_diagnostics_obj: TheoryDiagnostics,
) -> list[str]:
    """Build report lines for nonlinearity and theory-screening diagnostics.

    Brief:
        Formats the additional safeguards that were absent from the MATLAB GUI.

    Args:
        theory_diagnostics_obj: Calculated theory and breaking diagnostics.

    Returns:
        List of formatted diagnostic report lines.

    Warnings:
        The resulting status is advisory rather than a design-code decision.
    """
    return [
        format_value(
            "Wave steepness, H/L",
            theory_diagnostics_obj.wave_steepness_float,
            "-",
        ),
        format_value(
            "Relative wave height, H/d",
            theory_diagnostics_obj.relative_wave_height_float,
            "-",
        ),
        format_value(
            "Ursell number",
            theory_diagnostics_obj.ursell_number_float,
            "-",
        ),
        format_value(
            "Conservative breaking-screening height",
            theory_diagnostics_obj.limiting_breaking_height_float,
            "m",
        ),
        format_value(
            "Wave height / breaking-screening height",
            theory_diagnostics_obj.breaking_height_ratio_float,
            "-",
        ),
        f"Status: {theory_diagnostics_obj.applicability_status_str}",
        theory_diagnostics_obj.applicability_message_str,
    ]


def print_wave_report(
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
    theory_diagnostics_obj: TheoryDiagnostics,
) -> None:
    """Print a structured report of inputs, properties, and diagnostics.

    Brief:
        Composes small helpers into an auditable command-line report.

    Args:
        wave_input_obj: Physical regular-wave input case.
        wave_properties_obj: Calculated local and deep-water properties.
        theory_diagnostics_obj: Theory applicability and breaking diagnostics.

    Returns:
        None.

    Warnings:
        Screening diagnostics are advisory and are not design-code approval.
    """
    separator_str = "=" * 72
    divider_str = "-" * 72
    report_lines_list = [
        separator_str,
        "REGULAR WAVE HYDRODYNAMICS REPORT",
        separator_str,
        *build_input_report_lines(wave_input_obj),
        divider_str,
        *build_dispersion_report_lines(wave_properties_obj),
        *build_celerity_report_lines(wave_properties_obj),
        *build_energy_report_lines(wave_properties_obj),
        divider_str,
        *build_diagnostic_report_lines(theory_diagnostics_obj),
        separator_str,
    ]
    print("\n".join(report_lines_list))
