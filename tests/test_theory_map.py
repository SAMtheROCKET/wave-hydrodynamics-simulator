"""Test reconstructed theory-map coordinates, boundaries, and SVG export."""

from __future__ import annotations

from pathlib import Path

import pytest

from wave_hydrodynamics.models import WaveInput
from wave_hydrodynamics.theory_map import (
    DEEP_RELATIVE_DEPTH_LIMIT_FLOAT,
    SHALLOW_RELATIVE_DEPTH_LIMIT_FLOAT,
    assess_theory_map_position,
    calculate_chart_x_from_relative_depth,
    calculate_theory_region_boundaries,
    calculate_ursell_boundary_height,
)
from wave_hydrodynamics.theory_map_plot import export_theory_map_svg


def build_reference_wave_input() -> WaveInput:
    """Build the historical MATLAB example used by theory-map tests."""
    return WaveInput(
        water_depth_float=12.0,
        wave_height_float=3.0,
        wave_period_float=6.0,
        gravity_acceleration_float=9.81,
        water_density_float=1020.0,
    )


def test_historical_case_maps_to_expected_dimensionless_coordinates() -> None:
    """Verify the map coordinates use d/(gT²) and H/(gT²)."""
    assessment_obj = assess_theory_map_position(build_reference_wave_input())
    assert assessment_obj.relative_depth_coordinate_float == pytest.approx(
        12.0 / (9.81 * 6.0**2)
    )
    assert assessment_obj.relative_height_coordinate_float == pytest.approx(
        3.0 / (9.81 * 6.0**2)
    )
    assert assessment_obj.is_inside_chart_bool


def test_historical_case_uses_third_order_reference_region() -> None:
    """Verify the example remains in the reconstructed Stokes-III region."""
    assessment_obj = assess_theory_map_position(build_reference_wave_input())
    assert assessment_obj.reference_region_str == "STOKES 3RD-ORDER REGION"
    assert assessment_obj.current_solver_str == "AIRY / LINEAR WAVE THEORY"


def test_depth_regime_markers_are_derived_from_relative_depth() -> None:
    """Verify conventional d/L limits map to ordered x coordinates."""
    shallow_x_float = calculate_chart_x_from_relative_depth(
        SHALLOW_RELATIVE_DEPTH_LIMIT_FLOAT
    )
    deep_x_float = calculate_chart_x_from_relative_depth(
        DEEP_RELATIVE_DEPTH_LIMIT_FLOAT
    )
    assert shallow_x_float == pytest.approx(0.0024208755, rel=1.0e-7)
    assert deep_x_float == pytest.approx(0.0792808128, rel=1.0e-7)
    assert shallow_x_float < deep_x_float


def test_reconstructed_boundaries_are_positive_and_ordered() -> None:
    """Verify the principal boundaries remain physically ordered."""
    boundaries_tuple = calculate_theory_region_boundaries(0.03)
    assert all(value_float > 0.0 for value_float in boundaries_tuple)
    assert boundaries_tuple[0] < boundaries_tuple[1]
    assert boundaries_tuple[1] < boundaries_tuple[2]
    assert boundaries_tuple[2] < boundaries_tuple[3]


def test_ursell_boundary_is_positive() -> None:
    """Verify the transformed H*L²/d³=26 boundary is finite and positive."""
    boundary_height_float = calculate_ursell_boundary_height(0.005)
    assert boundary_height_float == pytest.approx(6.951051e-4, rel=1.0e-6)


def test_vector_map_exports_as_svg(tmp_path: Path) -> None:
    """Verify the public map can be generated without a source raster image."""
    output_path_obj = tmp_path / "theory_map.svg"
    export_theory_map_svg(output_path_obj)
    svg_text_str = output_path_obj.read_text(encoding="utf-8")
    assert "<svg" in svg_text_str
    assert "Wave-Theory Applicability Map" in svg_text_str
