"""Generate the repository's original vector wave-theory applicability map."""

from __future__ import annotations

from pathlib import Path

from wave_hydrodynamics.theory_map_plot import export_theory_map_svg

OUTPUT_PATH_OBJ: Path = Path("docs/assets/wave_theory_validity_map.svg")


def main() -> None:
    """Generate the source-attributed vector theory-map asset.

    Brief:
        Exports the shared programmatic map implementation as an SVG file.

    Args:
        None.

    Returns:
        None.

    Warnings:
        Run from the repository root so the relative output path is correct.
    """
    export_theory_map_svg(OUTPUT_PATH_OBJ)
    print(f"Generated: {OUTPUT_PATH_OBJ}")


if __name__ == "__main__":
    main()
