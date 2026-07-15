"""Render the independently reconstructed wave-theory map as vector art."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from wave_hydrodynamics.theory_map import (
    DEEP_RELATIVE_DEPTH_LIMIT_FLOAT,
    DEEP_WATER_BREAKING_STEEPNESS_FLOAT,
    SHALLOW_BREAKING_RATIO_FLOAT,
    SHALLOW_RELATIVE_DEPTH_LIMIT_FLOAT,
    THEORY_MAP_X_MAX_FLOAT,
    THEORY_MAP_X_MIN_FLOAT,
    THEORY_MAP_Y_MAX_FLOAT,
    THEORY_MAP_Y_MIN_FLOAT,
    TheoryMapAssessment,
    calculate_chart_x_from_relative_depth,
    calculate_theory_region_boundaries,
    calculate_ursell_boundary_height,
)

MAP_BACKGROUND_HEX: str = "#F7F5F0"
MAP_GRID_HEX: str = "#D7D9DE"
MAP_LINE_HEX: str = "#243447"
MAP_LINEAR_HEX: str = "#DDEAF2"
MAP_STOKES_II_HEX: str = "#E8E2D5"
MAP_STOKES_III_HEX: str = "#E3D8C8"
MAP_STOKES_IV_HEX: str = "#D7C6AE"
MAP_CNOIDAL_HEX: str = "#DDE8D5"
MAP_MARKER_HEX: str = "#D99A2B"
MAP_STREAM_HATCH_HEX: str = "#7B8794"

BoundaryArraysTuple = tuple[
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
]


def build_theory_map_figure(
    assessment_obj: TheoryMapAssessment | None = None,
    figure_size_tuple: tuple[float, float] = (7.2, 6.6),
) -> Figure:
    """Build a complete standalone vector theory-map figure.

    Brief:
        Creates a reusable Matplotlib figure for GUI display or SVG export.

    Args:
        assessment_obj: Optional current wave-case map assessment.
        figure_size_tuple: Figure width and height in inches.

    Returns:
        Fully rendered Matplotlib Figure object.

    Warnings:
        Region boundaries are reconstructed guidance, not a design standard.
    """
    figure_obj = Figure(figsize=figure_size_tuple, dpi=120)
    axes_obj = figure_obj.add_subplot(111)
    draw_theory_map(axes_obj, assessment_obj)
    figure_obj.subplots_adjust(
        left=0.13,
        right=0.97,
        top=0.93,
        bottom=0.20,
    )
    return figure_obj


def draw_theory_map(
    axes_obj: Axes,
    assessment_obj: TheoryMapAssessment | None = None,
) -> None:
    """Draw the reconstructed validity map on an existing axes.

    Brief:
        Renders vector regions, boundaries, labels, citation, and case point.

    Args:
        axes_obj: Matplotlib axes receiving the complete map.
        assessment_obj: Optional current wave-case map assessment.

    Returns:
        None.

    Warnings:
        The map is independently reconstructed from cited reference material.
    """
    horizontal_values_ndarray = np.logspace(
        np.log10(THEORY_MAP_X_MIN_FLOAT),
        np.log10(THEORY_MAP_X_MAX_FLOAT),
        500,
    )
    boundary_arrays_tuple = _calculate_boundary_arrays(
        horizontal_values_ndarray
    )
    _configure_axes(axes_obj)
    _draw_primary_regions(
        axes_obj,
        horizontal_values_ndarray,
        boundary_arrays_tuple,
    )
    _draw_reference_boundaries(
        axes_obj,
        horizontal_values_ndarray,
        boundary_arrays_tuple,
    )
    _draw_depth_regimes(axes_obj)
    _draw_region_labels(axes_obj)
    _draw_source_note(axes_obj)
    if assessment_obj is not None:
        _draw_case_marker(axes_obj, assessment_obj)


def _calculate_boundary_arrays(
    horizontal_values_ndarray: np.ndarray,
) -> BoundaryArraysTuple:
    """Calculate all vector boundary ordinates across the map domain.

    Brief:
        Evaluates reconstructed and equation-derived curves on one x grid.

    Args:
        horizontal_values_ndarray: Positive logarithmically spaced x values.

    Returns:
        Arrays for linear, Stokes-II, Stokes-III, breaking, and Ursell curves.

    Warnings:
        Ursell values may extend above the plotted vertical range.
    """
    boundary_rows_list = [
        calculate_theory_region_boundaries(float(x_value_float))
        for x_value_float in horizontal_values_ndarray
    ]
    boundary_matrix_ndarray = np.asarray(boundary_rows_list)
    ursell_values_ndarray = np.asarray(
        [
            calculate_ursell_boundary_height(float(x_value_float))
            for x_value_float in horizontal_values_ndarray
        ]
    )
    return (
        boundary_matrix_ndarray[:, 0],
        boundary_matrix_ndarray[:, 1],
        boundary_matrix_ndarray[:, 2],
        boundary_matrix_ndarray[:, 3],
        ursell_values_ndarray,
    )


def _configure_axes(axes_obj: Axes) -> None:
    """Configure logarithmic axes and restrained engineering styling.

    Brief:
        Establishes the fixed map domain, labels, grid, and background.

    Args:
        axes_obj: Matplotlib axes being configured.

    Returns:
        None.

    Warnings:
        Axis ranges intentionally follow the cited reference-map domain.
    """
    axes_obj.clear()
    axes_obj.set_xscale("log")
    axes_obj.set_yscale("log")
    axes_obj.set_xlim(THEORY_MAP_X_MIN_FLOAT, THEORY_MAP_X_MAX_FLOAT)
    axes_obj.set_ylim(THEORY_MAP_Y_MIN_FLOAT, THEORY_MAP_Y_MAX_FLOAT)
    axes_obj.set_facecolor(MAP_BACKGROUND_HEX)
    axes_obj.grid(
        True,
        which="both",
        color=MAP_GRID_HEX,
        linewidth=0.55,
        alpha=0.55,
    )
    axes_obj.set_xlabel(r"Relative depth, $d/(gT^2)$")
    axes_obj.set_ylabel(r"Relative wave height, $H/(gT^2)$")
    axes_obj.set_title(
        "Wave-Theory Applicability Map",
        fontsize=14,
        fontweight="bold",
        pad=12,
    )


def _draw_primary_regions(
    axes_obj: Axes,
    horizontal_values_ndarray: np.ndarray,
    boundary_arrays_tuple: BoundaryArraysTuple,
) -> None:
    """Shade the principal theory regions and stream-function overlap.

    Brief:
        Adds restrained fills beneath the visible vector boundaries.
    Args:
        axes_obj: Axes receiving fills.
        horizontal_values_ndarray: Shared x coordinates.
        boundary_arrays_tuple: Calculated boundary y arrays.
    Returns:
        None.
    Warnings:
        Hatching denotes overlapping applicability.
    """
    lower_arrays_tuple = (
        np.full_like(horizontal_values_ndarray, THEORY_MAP_Y_MIN_FLOAT),
        boundary_arrays_tuple[0],
        boundary_arrays_tuple[1],
        boundary_arrays_tuple[2],
    )
    upper_arrays_tuple = boundary_arrays_tuple[:4]
    region_colors_tuple = (
        MAP_LINEAR_HEX,
        MAP_STOKES_II_HEX,
        MAP_STOKES_III_HEX,
        MAP_STOKES_IV_HEX,
    )
    for lower_array, upper_array, color_str in zip(
        lower_arrays_tuple,
        upper_arrays_tuple,
        region_colors_tuple,
        strict=True,
    ):
        _fill_theory_region(
            axes_obj,
            horizontal_values_ndarray,
            lower_array,
            upper_array,
            color_str,
        )
    _draw_stream_function_hatching(
        axes_obj,
        horizontal_values_ndarray,
        boundary_arrays_tuple[1],
        boundary_arrays_tuple[3],
    )


def _fill_theory_region(
    axes_obj: Axes,
    horizontal_values_ndarray: np.ndarray,
    lower_values_ndarray: np.ndarray,
    upper_values_ndarray: np.ndarray,
    fill_color_str: str,
) -> None:
    """Fill one reconstructed theory region with restrained styling.

    Brief:
        Centralizes repeated vector fill-between configuration.

    Args:
        axes_obj: Matplotlib axes receiving the filled region.
        horizontal_values_ndarray: Shared x coordinates for the region.
        lower_values_ndarray: Lower y boundary values.
        upper_values_ndarray: Upper y boundary values.
        fill_color_str: Hex color used for the region fill.

    Returns:
        None.

    Warnings:
        Region fills are visual guidance rather than solver guarantees.
    """
    axes_obj.fill_between(
        horizontal_values_ndarray,
        lower_values_ndarray,
        upper_values_ndarray,
        color=fill_color_str,
        alpha=0.62,
    )


def _draw_stream_function_hatching(
    axes_obj: Axes,
    horizontal_values_ndarray: np.ndarray,
    lower_values_ndarray: np.ndarray,
    upper_values_ndarray: np.ndarray,
) -> None:
    """Overlay the stream-function applicability band as vector hatching.

    Brief:
        Communicates overlapping applicability without an exclusive fill.

    Args:
        axes_obj: Matplotlib axes receiving the hatched band.
        horizontal_values_ndarray: Shared x coordinates for the band.
        lower_values_ndarray: Lower reconstructed overlap boundary.
        upper_values_ndarray: Breaking-envelope upper boundary.

    Returns:
        None.

    Warnings:
        The overlap band is approximate and intentionally non-exclusive.
    """
    axes_obj.fill_between(
        horizontal_values_ndarray,
        lower_values_ndarray,
        upper_values_ndarray,
        facecolor="none",
        hatch="////",
        edgecolor=MAP_STREAM_HATCH_HEX,
        linewidth=0.0,
        alpha=0.35,
    )


def _draw_reference_boundaries(
    axes_obj: Axes,
    horizontal_values_ndarray: np.ndarray,
    boundary_arrays_tuple: BoundaryArraysTuple,
) -> None:
    """Draw reconstructed theory boundaries and analytical guide lines.

    Brief:
        Separates curve rendering from region fills and annotations.

    Args:
        axes_obj: Matplotlib axes receiving the boundaries.
        horizontal_values_ndarray: Shared x coordinates for all boundaries.
        boundary_arrays_tuple: Calculated map-boundary y arrays.

    Returns:
        None.

    Warnings:
        Two order-separation curves use independently digitized source points.
    """
    _draw_principal_boundary_curves(
        axes_obj,
        horizontal_values_ndarray,
        boundary_arrays_tuple,
    )
    _draw_analytical_guide_lines(
        axes_obj,
        horizontal_values_ndarray,
        boundary_arrays_tuple[4],
    )


def _draw_principal_boundary_curves(
    axes_obj: Axes,
    horizontal_values_ndarray: np.ndarray,
    boundary_arrays_tuple: BoundaryArraysTuple,
) -> None:
    """Draw the four principal reconstructed region-separation curves.

    Brief:
        Applies one consistent vector style to the main theory boundaries.

    Args:
        axes_obj: Matplotlib axes receiving the boundary curves.
        horizontal_values_ndarray: Shared x coordinates for all boundaries.
        boundary_arrays_tuple: Calculated map-boundary y arrays.

    Returns:
        None.

    Warnings:
        Curves combine analytical reconstruction and digitized reference data.
    """
    for boundary_array in boundary_arrays_tuple[:4]:
        axes_obj.plot(
            horizontal_values_ndarray,
            boundary_array,
            color=MAP_LINE_HEX,
            linewidth=1.55,
        )


def _draw_analytical_guide_lines(
    axes_obj: Axes,
    horizontal_values_ndarray: np.ndarray,
    ursell_values_ndarray: np.ndarray,
) -> None:
    """Draw Ursell and shallow/deep breaking-limit guide relationships.

    Brief:
        Shows equation-derived guides separately from region boundaries.

    Args:
        axes_obj: Matplotlib axes receiving the guide lines.
        horizontal_values_ndarray: Shared x coordinates for the guides.
        ursell_values_ndarray: H*L^2/d^3=26 transformed y coordinates.

    Returns:
        None.

    Warnings:
        Guide lines may extend beyond the visible map domain.
    """
    axes_obj.plot(
        horizontal_values_ndarray,
        ursell_values_ndarray,
        color=MAP_LINE_HEX,
        linewidth=1.35,
        linestyle="--",
    )
    axes_obj.plot(
        horizontal_values_ndarray,
        SHALLOW_BREAKING_RATIO_FLOAT * horizontal_values_ndarray,
        color=MAP_LINE_HEX,
        linewidth=0.9,
        linestyle=":",
    )
    axes_obj.axhline(
        DEEP_WATER_BREAKING_STEEPNESS_FLOAT / (2.0 * np.pi),
        color=MAP_LINE_HEX,
        linewidth=0.9,
        linestyle=":",
    )


def _draw_depth_regimes(axes_obj: Axes) -> None:
    """Draw exact shallow and deep thresholds derived from d/L.

    Brief:
        Converts d/L=1/20 and d/L=1/2 using the dispersion relation.

    Args:
        axes_obj: Matplotlib axes receiving threshold lines and labels.

    Returns:
        None.

    Warnings:
        Thresholds are conventional depth-regime classifications.
    """
    shallow_x_float = calculate_chart_x_from_relative_depth(
        SHALLOW_RELATIVE_DEPTH_LIMIT_FLOAT
    )
    deep_x_float = calculate_chart_x_from_relative_depth(
        DEEP_RELATIVE_DEPTH_LIMIT_FLOAT
    )
    for boundary_x_float in (shallow_x_float, deep_x_float):
        axes_obj.axvline(
            boundary_x_float,
            color=MAP_LINE_HEX,
            linewidth=1.0,
            linestyle="--",
        )
    _draw_depth_regime_labels(axes_obj)


def _draw_depth_regime_labels(axes_obj: Axes) -> None:
    """Place shallow, intermediate, and deep-water labels on the map.

    Brief:
        Keeps depth-regime typography separate from threshold calculations.

    Args:
        axes_obj: Matplotlib axes receiving depth-regime text.

    Returns:
        None.

    Warnings:
        Label positions are presentation choices, not analytical boundaries.
    """
    label_specs_list = [
        (8.0e-4, "SHALLOW\nWATER"),
        (1.3e-2, "INTERMEDIATE DEPTH"),
        (1.25e-1, "DEEP\nWATER"),
    ]
    for x_float, label_str in label_specs_list:
        axes_obj.text(
            x_float,
            6.2e-5,
            label_str,
            ha="center",
            va="bottom",
            fontsize=8.5,
        )


def _draw_region_labels(axes_obj: Axes) -> None:
    """Place theory-region and analytical-criterion labels on the map.

    Brief:
        Adds original typography rather than copying source artwork.

    Args:
        axes_obj: Matplotlib axes receiving all map labels.

    Returns:
        None.

    Warnings:
        Labels summarize approximate applicability regions.
    """
    _draw_theory_name_labels(axes_obj)
    _draw_criterion_labels(axes_obj)


def _draw_theory_name_labels(axes_obj: Axes) -> None:
    """Place concise names for the principal reconstructed theory regions.

    Brief:
        Centralizes theory-name positioning and visual hierarchy.

    Args:
        axes_obj: Matplotlib axes receiving theory names.

    Returns:
        None.

    Warnings:
        Region names are applicability guidance, not automatic solver choices.
    """
    label_specs_list = [
        (0.030, 2.0e-4, "LINEAR / AIRY"),
        (0.080, 2.0e-3, "STOKES II"),
        (0.090, 9.5e-3, "STOKES III"),
        (0.100, 1.85e-2, "STOKES IV"),
        (0.0011, 2.4e-4, "CNOIDAL"),
        (0.0038, 1.25e-3, "STREAM-FUNCTION\nOVERLAP"),
    ]
    for x_float, y_float, text_str in label_specs_list:
        axes_obj.text(
            x_float,
            y_float,
            text_str,
            ha="center",
            va="center",
            fontsize=8.7,
            fontweight="semibold",
            color=MAP_LINE_HEX,
        )


def _draw_criterion_labels(axes_obj: Axes) -> None:
    """Label the equation-derived guide relationships on the vector map.

    Brief:
        Documents the physical criteria directly beside their plotted guides.

    Args:
        axes_obj: Matplotlib axes receiving criterion annotations.

    Returns:
        None.

    Warnings:
        Text positions are manually selected for readability.
    """
    axes_obj.text(
        7.0e-4,
        5.8e-4,
        r"$H/d=0.78$ shallow breaking guide",
        rotation=37,
        fontsize=7.6,
        color=MAP_LINE_HEX,
    )
    axes_obj.text(
        2.1e-2,
        2.45e-2,
        r"$H_0/L_0=0.14$ deep-water guide",
        fontsize=7.6,
        color=MAP_LINE_HEX,
    )
    axes_obj.text(
        4.4e-3,
        5.9e-4,
        r"$HL^2/d^3=26$",
        fontsize=7.6,
        rotation=51,
        color=MAP_LINE_HEX,
    )
    axes_obj.text(
        1.25e-2,
        2.0e-3,
        r"$H=H_b/4$",
        fontsize=7.6,
        color=MAP_LINE_HEX,
    )


def _draw_source_note(axes_obj: Axes) -> None:
    """Add source lineage and reconstruction status below the chart.

    Brief:
        Makes attribution and non-equivalence to the source figure explicit.

    Args:
        axes_obj: Matplotlib axes receiving the citation text.

    Returns:
        None.

    Warnings:
        Citation text should remain with redistributed chart exports.
    """
    source_text_str = (
        "Original vector reconstruction inspired by the wave-theory map "
        "attributed to Le Méhauté (1976), as reproduced in Sundar (2016), "
        "Fig. 5.2. Analytical guides are equation-derived; remaining curves "
        "use independently digitized reference points."
    )
    axes_obj.text(
        0.5,
        -0.19,
        source_text_str,
        transform=axes_obj.transAxes,
        ha="center",
        va="top",
        fontsize=7.2,
        color="#4B5563",
        wrap=True,
    )


def _draw_case_marker(
    axes_obj: Axes,
    assessment_obj: TheoryMapAssessment,
) -> None:
    """Draw the current user case directly in physical map coordinates.

    Brief:
        Places a highlighted point without any source-image pixel calibration.

    Args:
        axes_obj: Matplotlib axes receiving the current-case marker.
        assessment_obj: Current wave-case theory-map assessment.

    Returns:
        None.

    Warnings:
        Points outside the displayed domain are intentionally not clipped in.
    """
    if not assessment_obj.is_inside_chart_bool:
        return
    point_tuple = (
        assessment_obj.relative_depth_coordinate_float,
        assessment_obj.relative_height_coordinate_float,
    )
    axes_obj.scatter(
        [point_tuple[0]],
        [point_tuple[1]],
        s=120,
        marker="o",
        facecolor=MAP_MARKER_HEX,
        edgecolor="#111827",
        linewidth=1.8,
        zorder=10,
    )
    axes_obj.annotate(
        "Your case",
        xy=point_tuple,
        xytext=(14, 14),
        textcoords="offset points",
        fontsize=8.5,
        fontweight="bold",
        bbox={
            "boxstyle": "round,pad=0.35",
            "facecolor": "#FFFFFF",
            "edgecolor": "#111827",
            "alpha": 0.95,
        },
        arrowprops={"arrowstyle": "->", "color": "#111827"},
    )


def export_theory_map_svg(
    output_path_obj: Path,
    assessment_obj: TheoryMapAssessment | None = None,
) -> None:
    """Export the independently reconstructed map as an SVG file.

    Brief:
        Writes the same vector implementation used by the desktop GUI.

    Args:
        output_path_obj: Destination path for the generated SVG file.
        assessment_obj: Optional current wave case to highlight in the export.

    Returns:
        None.

    Warnings:
        Keep the embedded source-lineage note when redistributing the export.
    """
    output_path_obj.parent.mkdir(parents=True, exist_ok=True)
    figure_obj = build_theory_map_figure(assessment_obj)
    figure_obj.savefig(
        output_path_obj,
        format="svg",
        bbox_inches="tight",
    )
