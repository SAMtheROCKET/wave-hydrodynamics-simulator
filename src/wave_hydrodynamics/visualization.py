"""Animate the corrected regular wave and phase-consistent particle motion."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.text import Text
from numpy.typing import NDArray

from wave_hydrodynamics.constants import DEFAULT_ORBIT_POINT_COUNT_INT
from wave_hydrodynamics.kinematics import (
    calculate_free_surface_elevation,
    calculate_orbit_geometry,
    calculate_particle_state,
)
from wave_hydrodynamics.models import (
    SimulationGrid,
    WaveInput,
    WaveProperties,
)


class WaveAnimator:
    """Render a corrected Airy wave and underwater particle animation."""

    def __init__(
        self,
        wave_input_obj: WaveInput,
        wave_properties_obj: WaveProperties,
        simulation_grid_obj: SimulationGrid,
    ) -> None:
        """Initialize the animation with immutable physical and grid data.

        Brief:
            Stores the wave case and prepares Matplotlib artists on demand.

        Args:
            wave_input_obj: Physical regular-wave input case.
            wave_properties_obj: Calculated finite-depth wave properties.
            simulation_grid_obj: Spatial, temporal, and particle grid.

        Returns:
            None.

        Warnings:
            Animation rendering requires a compatible display backend
            unless the output is only being saved to a file.
        """
        self.wave_input_obj = wave_input_obj
        self.wave_properties_obj = wave_properties_obj
        self.simulation_grid_obj = simulation_grid_obj
        self.figure_obj: Figure | None = None
        self.axes_obj: Axes | None = None
        self.surface_line_obj: Line2D | None = None
        self.particle_line_obj: Line2D | None = None
        self.title_text_obj: Text | None = None

    def create_animation(self) -> FuncAnimation:
        """Create the Matplotlib animation object for one complete wave period.

        Brief:
            Builds static orbits once and updates the free surface and
            instantaneous phase-correct particle positions for each frame.

        Args:
            None.

        Returns:
            Configured Matplotlib FuncAnimation object.

        Warnings:
            Keep a reference to the returned object until showing or saving it.
        """
        self._initialize_figure()
        if self.figure_obj is None:
            raise RuntimeError("Animation figure has not been initialized.")
        self._draw_static_orbits()
        frame_count_int = len(
            self.simulation_grid_obj.time_coordinates_ndarray
        )
        frame_interval_float = (
            1000.0
            * self.wave_input_obj.wave_period_float
            / max(frame_count_int - 1, 1)
        )
        animation_obj = FuncAnimation(
            self.figure_obj,
            self._update_frame,
            frames=self.simulation_grid_obj.time_coordinates_ndarray,
            interval=frame_interval_float,
            blit=False,
            repeat=True,
        )
        return animation_obj

    def save_animation(
        self,
        animation_obj: FuncAnimation,
        output_path_path: Path,
        frames_per_second_int: int = 20,
    ) -> None:
        """Save the animation as a GIF using Matplotlib's Pillow writer.

        Brief:
            Provides a lightweight export path without external FFmpeg.

        Args:
            animation_obj: Previously created Matplotlib animation.
            output_path_path: Destination GIF file path.
            frames_per_second_int: Playback frame rate.

        Returns:
            None.

        Warnings:
            Large frame counts or figure sizes can produce large GIF files.
        """
        output_path_path.parent.mkdir(parents=True, exist_ok=True)
        writer_obj = PillowWriter(fps=frames_per_second_int)
        animation_obj.save(output_path_path, writer=writer_obj)

    def show_animation(self) -> None:
        """Display the prepared Matplotlib animation window interactively.

        Brief:
            Delegates event-loop handling to Matplotlib after creation.

        Args:
            None.

        Returns:
            None.

        Warnings:
            A graphical display backend is required.
        """
        plt.show()

    def _initialize_figure(self) -> None:
        """Create axes, labels, limits, and dynamic animation artists.

        Brief:
            Prepares the corrected MSL coordinate system and dynamic artists.
        Args:
            None.
        Returns:
            None.
        Warnings:
            This method must run before frame updates or orbit drawing.
        """
        self.figure_obj, self.axes_obj = plt.subplots(figsize=(12.0, 7.0))
        wavelength_float = self.wave_properties_obj.wavelength_float
        wave_amplitude_float = self.wave_input_obj.wave_height_float / 2.0
        depth_float = self.wave_input_obj.water_depth_float
        margin_float = max(wave_amplitude_float * 1.5, depth_float * 0.05)
        self.axes_obj.axhline(0.0, linestyle="--", label="Mean Sea Level")
        self.axes_obj.axhline(-depth_float, linestyle="-", label="Seabed")
        self.axes_obj.set_xlim(0.0, wavelength_float)
        self.axes_obj.set_ylim(
            -depth_float - margin_float,
            wave_amplitude_float,
        )
        self.axes_obj.set_xlabel("Horizontal propagation direction, x (m)")
        self.axes_obj.set_ylabel("Elevation relative to MSL, z (m)")
        self.axes_obj.grid(True)
        self.surface_line_obj, = self.axes_obj.plot([], [], marker="o")
        self.particle_line_obj, = self.axes_obj.plot([], [], "o")
        self.title_text_obj = self.axes_obj.set_title("")
        self.axes_obj.legend(loc="lower left")

    def _draw_single_orbit(
        self,
        center_x_float: float,
        center_z_float: float,
        horizontal_axis_float: float,
        vertical_axis_float: float,
        phase_angles_ndarray: NDArray[np.float64],
    ) -> None:
        """Draw one analytical particle-orbit ellipse on the active axes.

        Brief:
            Converts orbit semi-axes and a phase grid into an ellipse polyline.
        Args:
            center_x_float: Mean horizontal particle coordinate in metres.
            center_z_float: Mean vertical particle coordinate in metres.
            horizontal_axis_float: Horizontal orbit semi-axis in metres.
            vertical_axis_float: Vertical orbit semi-axis in metres.
            phase_angles_ndarray: Orbit phase samples in radians.
        Returns:
            None.
        Warnings:
            The figure axes must already exist.
        """
        if self.axes_obj is None:
            raise RuntimeError("Animation axes have not been initialized.")
        orbit_x_ndarray = (
            center_x_float
            - horizontal_axis_float * np.sin(phase_angles_ndarray)
        )
        orbit_z_ndarray = (
            center_z_float
            + vertical_axis_float * np.cos(phase_angles_ndarray)
        )
        self.axes_obj.plot(orbit_x_ndarray, orbit_z_ndarray, linewidth=0.8)

    def _draw_static_orbits(self) -> None:
        """Draw all mean particle-orbit ellipses using analytical semi-axes.

        Brief:
            Calculates orbit geometry once and draws every reference particle.
        Args:
            None.
        Returns:
            None.
        Warnings:
            The figure must be initialized before this method is called.
        """
        if self.axes_obj is None:
            raise RuntimeError(
                "Figure must be initialized before orbit drawing."
            )
        phase_angles_ndarray = np.linspace(
            0.0,
            2.0 * np.pi,
            DEFAULT_ORBIT_POINT_COUNT_INT,
            dtype=np.float64,
        )
        reference_x_ndarray = (
            self.simulation_grid_obj.particle_reference_x_ndarray
        )
        reference_z_ndarray = (
            self.simulation_grid_obj.particle_reference_z_ndarray
        )
        orbit_geometry_obj = calculate_orbit_geometry(
            reference_z_ndarray,
            self.wave_input_obj,
            self.wave_properties_obj,
        )
        for index_tuple in np.ndindex(reference_x_ndarray.shape):
            self._draw_single_orbit(
                float(reference_x_ndarray[index_tuple]),
                float(reference_z_ndarray[index_tuple]),
                float(
                    orbit_geometry_obj
                    .horizontal_semi_axis_ndarray[index_tuple]
                ),
                float(
                    orbit_geometry_obj
                    .vertical_semi_axis_ndarray[index_tuple]
                ),
                phase_angles_ndarray,
            )

    def _update_frame(self, time_float: float) -> tuple[Line2D, Line2D]:
        """Update free-surface and particle artists for one simulation time.

        Brief:
            Evaluates the wave field and updates dynamic plot artists.
        Args:
            time_float: Current animation time in seconds.
        Returns:
            Tuple containing the updated surface and particle line artists.
        Warnings:
            Animation artists must be initialized before this method is called.
        """
        if (
            self.surface_line_obj is None
            or self.particle_line_obj is None
            or self.title_text_obj is None
        ):
            raise RuntimeError("Animation artists have not been initialized.")
        horizontal_coordinates_ndarray = (
            self.simulation_grid_obj.horizontal_coordinates_ndarray
        )
        surface_elevation_ndarray = calculate_free_surface_elevation(
            horizontal_coordinates_ndarray,
            time_float,
            self.wave_input_obj,
            self.wave_properties_obj,
        )
        particle_state_obj = calculate_particle_state(
            self.simulation_grid_obj.particle_reference_x_ndarray,
            self.simulation_grid_obj.particle_reference_z_ndarray,
            time_float,
            self.wave_input_obj,
            self.wave_properties_obj,
        )
        self.surface_line_obj.set_data(
            horizontal_coordinates_ndarray,
            surface_elevation_ndarray,
        )
        self.particle_line_obj.set_data(
            particle_state_obj.horizontal_position_ndarray.ravel(),
            particle_state_obj.vertical_position_ndarray.ravel(),
        )
        self.title_text_obj.set_text(f"Time = {time_float:.3f} s")
        return self.surface_line_obj, self.particle_line_obj
