"""Format wave results for reusable desktop GUI tables."""

from __future__ import annotations

from wave_hydrodynamics.models import TheoryDiagnostics, WaveProperties

ResultRow = tuple[str, str, str]


def build_dispersion_rows(
    wave_properties_obj: WaveProperties,
) -> list[ResultRow]:
    """Build rows for depth regime and finite-depth dispersion quantities.

    Brief:
        Formats wavelength, depth, frequency, and wave-number outputs.

    Args:
        wave_properties_obj: Calculated finite-depth wave properties.

    Returns:
        List of quantity, formatted value, and unit tuples.

    Warnings:
        Formatting does not change stored numerical precision.
    """
    return [
        (
            "Water-depth regime",
            wave_properties_obj.water_depth_regime_str,
            "-",
        ),
        (
            "Finite-depth wavelength",
            f"{wave_properties_obj.wavelength_float:.6f}",
            "m",
        ),
        (
            "Deep-water wavelength",
            f"{wave_properties_obj.deep_water_wavelength_float:.6f}",
            "m",
        ),
        (
            "Relative depth, d/L",
            f"{wave_properties_obj.relative_depth_float:.6f}",
            "-",
        ),
        (
            "Angular frequency",
            f"{wave_properties_obj.angular_frequency_float:.6f}",
            "rad/s",
        ),
        (
            "Wave number",
            f"{wave_properties_obj.wave_number_float:.6f}",
            "1/m",
        ),
    ]


def build_celerity_rows(
    wave_properties_obj: WaveProperties,
) -> list[ResultRow]:
    """Build rows for phase and group propagation quantities.

    Brief:
        Formats celerities and the finite-depth group-velocity factor.

    Args:
        wave_properties_obj: Calculated finite-depth wave properties.

    Returns:
        List of quantity, formatted value, and unit tuples.

    Warnings:
        None.
    """
    return [
        (
            "Phase celerity",
            f"{wave_properties_obj.phase_celerity_float:.6f}",
            "m/s",
        ),
        (
            "Group celerity",
            f"{wave_properties_obj.group_celerity_float:.6f}",
            "m/s",
        ),
        (
            "Group velocity factor, n",
            f"{wave_properties_obj.group_velocity_factor_float:.6f}",
            "-",
        ),
    ]


def build_local_energy_rows(
    wave_properties_obj: WaveProperties,
) -> list[ResultRow]:
    """Build rows for local mean wave energy and energy flux.

    Brief:
        Formats local potential, kinetic, total energy, and flux outputs.

    Args:
        wave_properties_obj: Calculated finite-depth wave properties.

    Returns:
        List of quantity, formatted value, and unit tuples.

    Warnings:
        Mean energy values follow first-order linear wave theory.
    """
    return [
        (
            "Potential energy density",
            f"{wave_properties_obj.potential_energy_density_float:.6f}",
            "J/m²",
        ),
        (
            "Kinetic energy density",
            f"{wave_properties_obj.kinetic_energy_density_float:.6f}",
            "J/m²",
        ),
        (
            "Total mean wave energy density",
            f"{wave_properties_obj.total_energy_density_float:.6f}",
            "J/m²",
        ),
        (
            "Wave energy flux",
            f"{wave_properties_obj.energy_flux_float:.6f}",
            "W/m",
        ),
    ]


def build_shoaling_rows(
    wave_properties_obj: WaveProperties,
) -> list[ResultRow]:
    """Build rows for shoaling and equivalent deep-water quantities.

    Brief:
        Formats idealized flux-conserving shoaling transformation outputs.

    Args:
        wave_properties_obj: Calculated finite-depth wave properties.

    Returns:
        List of quantity, formatted value, and unit tuples.

    Warnings:
        Deep-water equivalents assume idealized energy-flux conservation.
    """
    return [
        (
            "Shoaling coefficient",
            f"{wave_properties_obj.shoaling_coefficient_float:.6f}",
            "-",
        ),
        (
            "Equivalent deep-water wave height",
            f"{wave_properties_obj.deep_water_wave_height_float:.6f}",
            "m",
        ),
        (
            "Equivalent deep-water energy flux",
            f"{wave_properties_obj.deep_water_energy_flux_float:.6f}",
            "W/m",
        ),
    ]


def build_energy_rows(
    wave_properties_obj: WaveProperties,
) -> list[ResultRow]:
    """Build all energy and shoaling rows for the result table.

    Brief:
        Composes local-energy and deep-water-transformation result groups.

    Args:
        wave_properties_obj: Calculated finite-depth wave properties.

    Returns:
        Complete list of energy and shoaling result rows.

    Warnings:
        Deep-water equivalents assume idealized energy-flux conservation.
    """
    return [
        *build_local_energy_rows(wave_properties_obj),
        *build_shoaling_rows(wave_properties_obj),
    ]


def build_property_rows(
    wave_properties_obj: WaveProperties,
) -> list[ResultRow]:
    """Build all human-readable rows for calculated wave properties.

    Brief:
        Composes focused result-formatting helpers into one GUI table payload.

    Args:
        wave_properties_obj: Calculated finite-depth wave properties.

    Returns:
        Complete list of quantity, formatted value, and unit tuples.

    Warnings:
        Formatting does not change the stored numerical precision.
    """
    return [
        *build_dispersion_rows(wave_properties_obj),
        *build_celerity_rows(wave_properties_obj),
        *build_energy_rows(wave_properties_obj),
    ]


def build_nonlinearity_rows(
    theory_diagnostics_obj: TheoryDiagnostics,
) -> list[ResultRow]:
    """Build rows for nonlinearity and relative wave-size diagnostics.

    Brief:
        Formats steepness, relative height, and Ursell-number quantities.

    Args:
        theory_diagnostics_obj: Calculated theory applicability diagnostics.

    Returns:
        List of diagnostic quantity, formatted value, and unit tuples.

    Warnings:
        The diagnostics are advisory rather than design-code approval.
    """
    return [
        (
            "Wave steepness, H/L",
            f"{theory_diagnostics_obj.wave_steepness_float:.6f}",
            "-",
        ),
        (
            "Relative wave height, H/d",
            f"{theory_diagnostics_obj.relative_wave_height_float:.6f}",
            "-",
        ),
        (
            "Ursell number",
            f"{theory_diagnostics_obj.ursell_number_float:.6f}",
            "-",
        ),
    ]


def build_breaking_rows(
    theory_diagnostics_obj: TheoryDiagnostics,
) -> list[ResultRow]:
    """Build rows for wave-breaking screening diagnostics.

    Brief:
        Formats Miche, depth-limited, and conservative screening quantities.

    Args:
        theory_diagnostics_obj: Calculated theory applicability diagnostics.

    Returns:
        List of diagnostic quantity, formatted value, and unit tuples.

    Warnings:
        Screening values are not a substitute for project design criteria.
    """
    depth_limited_height_float = (
        theory_diagnostics_obj.depth_limited_breaking_height_float
    )
    return [
        (
            "Miche breaking-screening height",
            f"{theory_diagnostics_obj.miche_breaking_height_float:.6f}",
            "m",
        ),
        (
            "Depth-limited breaking height",
            f"{depth_limited_height_float:.6f}",
            "m",
        ),
        (
            "Conservative limiting height",
            f"{theory_diagnostics_obj.limiting_breaking_height_float:.6f}",
            "m",
        ),
        (
            "Wave / limiting-height ratio",
            f"{theory_diagnostics_obj.breaking_height_ratio_float:.6f}",
            "-",
        ),
    ]


def build_diagnostic_rows(
    theory_diagnostics_obj: TheoryDiagnostics,
) -> list[ResultRow]:
    """Build all human-readable theory-screening diagnostic rows.

    Brief:
        Composes nonlinearity and breaking checks for the diagnostics tab.

    Args:
        theory_diagnostics_obj: Calculated theory applicability diagnostics.

    Returns:
        Complete list of diagnostic quantity, value, and unit tuples.

    Warnings:
        The diagnostics are advisory rather than design-code approval.
    """
    return [
        *build_nonlinearity_rows(theory_diagnostics_obj),
        *build_breaking_rows(theory_diagnostics_obj),
    ]
