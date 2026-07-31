"""Run the corrected Python translation of the MATLAB wave simulator."""

from __future__ import annotations

import argparse
from pathlib import Path

from wave_hydrodynamics.constants import (
    GRAVITY_ACCELERATION_FLOAT,
    SEAWATER_DENSITY_FLOAT,
)
from wave_hydrodynamics.diagnostics import calculate_theory_diagnostics
from wave_hydrodynamics.grid import create_simulation_grid
from wave_hydrodynamics.models import WaveInput, WaveProperties
from wave_hydrodynamics.reporting import print_wave_report
from wave_hydrodynamics.theories import WaveTheory, get_wave_theory
from wave_hydrodynamics.visualization import WaveAnimator


def build_argument_parser() -> argparse.ArgumentParser:
    """Build the command-line parser for one regular-wave simulation case.

    Brief:
        Defines physical inputs and optional animation controls while keeping
        physics calculations outside the executable entry point.

    Args:
        None.

    Returns:
        Configured ArgumentParser object.

    Warnings:
        Defaults reproduce the example case from the original MATLAB slides.
    """
    argument_parser_obj = argparse.ArgumentParser(
        description=(
            "Calculate and animate a finite-depth regular Airy wave with "
            "phase-consistent particle motion."
        )
    )
    argument_parser_obj.add_argument("--depth", type=float, default=12.0)
    argument_parser_obj.add_argument("--height", type=float, default=3.0)
    argument_parser_obj.add_argument("--period", type=float, default=6.0)
    argument_parser_obj.add_argument(
        "--gravity",
        type=float,
        default=GRAVITY_ACCELERATION_FLOAT,
    )
    argument_parser_obj.add_argument(
        "--density",
        type=float,
        default=SEAWATER_DENSITY_FLOAT,
    )
    argument_parser_obj.add_argument("--no-animation", action="store_true")
    argument_parser_obj.add_argument("--save-gif", type=Path, default=None)
    return argument_parser_obj


def create_wave_input(
    arguments_namespace: argparse.Namespace,
) -> WaveInput:
    """Convert parsed command-line values into the typed physical input model.

    Brief:
        Isolates CLI field names from the physics domain model.

    Args:
        arguments_namespace: Parsed command-line arguments.

    Returns:
        WaveInput object containing one regular-wave case.

    Warnings:
        Physical validation occurs inside the calculation layer.
    """
    return WaveInput(
        water_depth_float=arguments_namespace.depth,
        wave_height_float=arguments_namespace.height,
        wave_period_float=arguments_namespace.period,
        gravity_acceleration_float=arguments_namespace.gravity,
        water_density_float=arguments_namespace.density,
    )


def run_animation(
    wave_input_obj: WaveInput,
    wave_properties_obj: WaveProperties,
    wave_theory_obj: WaveTheory,
    save_gif_path: Path | None,
    no_animation_bool: bool,
) -> None:
    """Create, optionally save, and optionally display the wave animation.

    Brief:
        Keeps visualization orchestration out of the main application function.

    Args:
        wave_input_obj: Physical regular-wave input case.
        wave_properties_obj: Calculated finite-depth wave properties.
        wave_theory_obj: Active wave theory used for the animation.
        save_gif_path: Optional destination path for a GIF animation.
        no_animation_bool: Whether to suppress the interactive display window.

    Returns:
        None.

    Warnings:
        Saving a GIF can be memory intensive for large simulation grids.
    """
    simulation_grid_obj = create_simulation_grid(
        wave_input_obj,
        wave_properties_obj,
    )
    wave_animator_obj = WaveAnimator(
        wave_input_obj,
        wave_properties_obj,
        simulation_grid_obj,
        wave_theory_obj,
    )
    animation_obj = wave_animator_obj.create_animation()
    if save_gif_path is not None:
        wave_animator_obj.save_animation(animation_obj, save_gif_path)
    if not no_animation_bool:
        wave_animator_obj.show_animation()


def main() -> None:
    """Calculate, report, and optionally animate one regular-wave case.

    Brief:
        Coordinates typed input creation, modular calculations, diagnostics,
        reporting, and visualization through a deliberately thin entry point.

    Args:
        None.

    Returns:
        None.

    Warnings:
        The core model is first-order Airy theory with separate diagnostics.
    """
    argument_parser_obj = build_argument_parser()
    arguments_namespace = argument_parser_obj.parse_args()
    wave_input_obj = create_wave_input(arguments_namespace)
    wave_theory_obj = get_wave_theory()
    wave_properties_obj = wave_theory_obj.calculate_wave_properties(
        wave_input_obj
    )
    theory_diagnostics_obj = calculate_theory_diagnostics(
        wave_input_obj,
        wave_properties_obj,
    )
    print_wave_report(
        wave_input_obj,
        wave_properties_obj,
        theory_diagnostics_obj,
    )
    should_animate_bool = (
        not arguments_namespace.no_animation
        or arguments_namespace.save_gif is not None
    )
    if should_animate_bool:
        run_animation(
            wave_input_obj,
            wave_properties_obj,
            wave_theory_obj,
            arguments_namespace.save_gif,
            arguments_namespace.no_animation,
        )


if __name__ == "__main__":
    main()
