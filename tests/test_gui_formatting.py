"""Test formatting helpers used by the desktop GUI result tables."""

from wave_hydrodynamics.diagnostics import calculate_theory_diagnostics
from wave_hydrodynamics.gui.formatting import (
    build_diagnostic_rows,
    build_property_rows,
)
from wave_hydrodynamics.models import WaveInput
from wave_hydrodynamics.properties import calculate_wave_properties


def create_example_wave_input() -> WaveInput:
    """Create the historical MATLAB demonstration case for GUI tests."""
    return WaveInput(
        water_depth_float=12.0,
        wave_height_float=3.0,
        wave_period_float=6.0,
        gravity_acceleration_float=9.81,
        water_density_float=1020.0,
    )


def test_property_rows_include_regime_and_energy_flux() -> None:
    """Confirm the GUI result table exposes key wave-property outputs."""
    wave_input_obj = create_example_wave_input()
    wave_properties_obj = calculate_wave_properties(wave_input_obj)
    result_rows_list = build_property_rows(wave_properties_obj)
    row_labels_set = {
        result_row_tuple[0]
        for result_row_tuple in result_rows_list
    }
    assert "Water-depth regime" in row_labels_set
    assert "Wave energy flux" in row_labels_set


def test_diagnostic_rows_include_ursell_and_breaking_checks() -> None:
    """Confirm the diagnostics table exposes nonlinear screening quantities."""
    wave_input_obj = create_example_wave_input()
    wave_properties_obj = calculate_wave_properties(wave_input_obj)
    diagnostics_obj = calculate_theory_diagnostics(
        wave_input_obj,
        wave_properties_obj,
    )
    result_rows_list = build_diagnostic_rows(diagnostics_obj)
    row_labels_set = {
        result_row_tuple[0]
        for result_row_tuple in result_rows_list
    }
    assert "Ursell number" in row_labels_set
    assert "Conservative limiting height" in row_labels_set
