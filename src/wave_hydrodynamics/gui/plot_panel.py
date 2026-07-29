"""Embed and animate a premium regular-wave visualization inside Tkinter."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from wave_hydrodynamics.constants import DEFAULT_ORBIT_POINT_COUNT_INT
from wave_hydrodynamics.grid import create_simulation_grid
from wave_hydrodynamics.kinematics import (
    calculate_material_free_surface_coordinates,
    calculate_orbit_geometry,
    calculate_particle_state,
)
from wave_hydrodynamics.models import SimulationGrid, WaveInput, WaveProperties
from wave_hydrodynamics.wave_base import calculate_wave_base_depth

FIGURE_BACKGROUND_HEX: str = "#F6F8FB"
AXES_BACKGROUND_HEX: str = "#FCFDFE"
SURFACE_HEX: str = "#1167B1"
PARTICLE_HEX: str = "#E6A700"
ORBIT_HEX: str = "#7890A8"
MEAN_SEA_LEVEL_HEX: str = "#94A3B8"
SEABED_HEX: str = "#6B5E53"
WAVE_BASE_HEX: str = "#7C8BA1"
TEXT_HEX: str = "#172033"


class WavePlotPanel(ttk.Frame):
    """Display an embedded phase-consistent wave and particle animation."""

    def __init__(self, parent_widget: tk.Misc) -> None:
        """Initialize the embedded figure and animation state.

        Brief:
            Creates a reusable plot panel that stays idle until user action.

        Args:
            parent_widget: Parent Tk widget that owns this frame.

        Returns:
            None.

        Warnings:
            A working Tk graphical environment is required for display.
        """
        super().__init__(parent_widget)
        self.figure_obj = Figure(
            figsize=(9.5, 6.5),
            dpi=100,
            facecolor=FIGURE_BACKGROUND_HEX,
        )
        self.axes_obj = self.figure_obj.add_subplot(111)
        self.canvas_obj = FigureCanvasTkAgg(self.figure_obj, master=self)  # type: ignore[no-untyped-call]
        self.canvas_obj.get_tk_widget().pack(fill=tk.BOTH, expand=True)  # type: ignore[no-untyped-call]
        self.wave_input_obj: WaveInput | None = None
        self.wave_properties_obj: WaveProperties | None = None
        self.simulation_grid_obj: SimulationGrid | None = None
        self.surface_line_obj: Line2D | None = None
        self.particle_line_obj: Line2D | None = None
        self.current_frame_index_int = 0
        self.animation_job_str: str | None = None
        self.is_running_bool = False
        self.draw_placeholder()

    def draw_placeholder(self) -> None:
        """Draw a polished idle state before the first calculation.

        Brief:
            Keeps the dashboard informative without starting any simulation.

        Args:
            None.

        Returns:
            None.

        Warnings:
            Existing plot content is cleared.
        """
        self.axes_obj.clear()
        self.axes_obj.set_facecolor(AXES_BACKGROUND_HEX)
        self.axes_obj.text(
            0.5,
            0.54,
            "WAVE HYDRODYNAMICS SIMULATOR",
            ha="center",
            va="center",
            fontsize=18,
            fontweight="bold",
            color=TEXT_HEX,
            transform=self.axes_obj.transAxes,
        )
        self.axes_obj.text(
            0.5,
            0.44,
            "Enter a wave case, then select Calculate and Simulate",
            ha="center",
            va="center",
            fontsize=11,
            color="#5E6B7A",
            transform=self.axes_obj.transAxes,
        )
        self.axes_obj.set_axis_off()
        self.canvas_obj.draw_idle()  # type: ignore[no-untyped-call]

    def configure_wave_case(
        self,
        wave_input_obj: WaveInput,
        wave_properties_obj: WaveProperties,
    ) -> None:
        """Prepare and start a newly calculated physical wave case.

        Brief:
            Rebuilds the grid, visual artists, and timer after explicit action.

        Args:
            wave_input_obj: Validated physical regular-wave inputs.
            wave_properties_obj: Calculated wave properties.

        Returns:
            None.

        Warnings:
            Any currently running animation is stopped and replaced.
        """
        self.stop_animation()
        self.wave_input_obj = wave_input_obj
        self.wave_properties_obj = wave_properties_obj
        self.simulation_grid_obj = create_simulation_grid(
            wave_input_obj,
            wave_properties_obj,
        )
        self.current_frame_index_int = 0
        self._initialize_axes()
        self._draw_static_orbits()
        self._create_dynamic_artists()
        self.update_frame(0)
        self.start_animation()

    def _initialize_axes(self) -> None:
        """Create premium axes using the corrected MSL coordinate system.

        Brief:
            Sets one wavelength with room for material-surface excursion.
        Args:
            None.
        Returns:
            None.
        Warnings:
            A configured wave case is required.
        """
        wave_input_obj, wave_properties_obj = self._require_wave_case()
        wave_amplitude_float = wave_input_obj.wave_height_float / 2.0
        horizontal_margin_float = max(wave_amplitude_float * 1.4, 0.25)
        vertical_margin_float = max(
            wave_amplitude_float * 1.5,
            wave_input_obj.water_depth_float * 0.05,
        )
        self.axes_obj.clear()
        self.axes_obj.set_axis_on()
        self.axes_obj.set_facecolor(AXES_BACKGROUND_HEX)
        self.axes_obj.axhline(
            0.0,
            color=MEAN_SEA_LEVEL_HEX,
            linestyle="--",
            linewidth=1.2,
            label="Mean Sea Level",
        )
        self.axes_obj.axhline(
            -wave_input_obj.water_depth_float,
            color=SEABED_HEX,
            linewidth=2.0,
            label="Seabed",
        )
        self._draw_wave_base_reference()
        self._configure_axis_limits(
            horizontal_margin_float,
            vertical_margin_float,
        )
        self.axes_obj.set_xlabel("Horizontal propagation direction, x (m)")
        self.axes_obj.set_ylabel("Elevation relative to MSL, z (m)")
        self.axes_obj.grid(
            True,
            color="#D9E0E8",
            alpha=0.7,
            linewidth=0.7,
        )
        self.axes_obj.tick_params(colors=TEXT_HEX)
        self.axes_obj.legend(loc="lower left", frameon=True)

    def _draw_wave_base_reference(self) -> None:
        """Draw the conventional L/2 wave base when it lies above seabed.

        Brief:
            Marks the depth below which deep-water orbital motion is commonly
            treated as practically negligible for engineering visualization.

        Args:
            None.

        Returns:
            None.

        Warnings:
            Exact Airy kinematics do not become mathematically zero at L/2.
        """
        wave_input_obj, wave_properties_obj = self._require_wave_case()
        wave_base_depth_float = calculate_wave_base_depth(
            wave_properties_obj.wavelength_float
        )
        if wave_input_obj.water_depth_float <= wave_base_depth_float:
            return
        self.axes_obj.axhline(
            -wave_base_depth_float,
            color=WAVE_BASE_HEX,
            linestyle=":",
            linewidth=1.4,
            label="Conventional wave base, z = -L/2",
        )

    def _configure_axis_limits(
        self,
        horizontal_margin_float: float,
        vertical_margin_float: float,
    ) -> None:
        """Configure plot limits around one wavelength and the full depth.

        Brief:
            Keeps axis-limit arithmetic separate from visual axis styling.

        Args:
            horizontal_margin_float: Extra x margin in metres.
            vertical_margin_float: Extra z margin in metres.

        Returns:
            None.

        Warnings:
            A configured wave case is required.
        """
        wave_input_obj, wave_properties_obj = self._require_wave_case()
        wave_amplitude_float = wave_input_obj.wave_height_float / 2.0
        self.axes_obj.set_xlim(
            -horizontal_margin_float,
            wave_properties_obj.wavelength_float + horizontal_margin_float,
        )
        self.axes_obj.set_ylim(
            -wave_input_obj.water_depth_float - vertical_margin_float,
            wave_amplitude_float + vertical_margin_float,
        )

    def _draw_static_orbits(self) -> None:
        """Draw all analytical particle-orbit paths in one restrained color.

        Brief:
            Shows depth decay without the random Matplotlib color cycle.

        Args:
            None.

        Returns:
            None.

        Warnings:
            A simulation grid must already exist.
        """
        wave_input_obj, wave_properties_obj = self._require_wave_case()
        simulation_grid_obj = self._require_simulation_grid()
        phase_angles_ndarray = np.linspace(
            0.0,
            2.0 * np.pi,
            DEFAULT_ORBIT_POINT_COUNT_INT,
            dtype=np.float64,
        )
        orbit_geometry_obj = calculate_orbit_geometry(
            simulation_grid_obj.particle_reference_z_ndarray,
            wave_input_obj,
            wave_properties_obj,
        )
        for index_tuple in np.ndindex(
            simulation_grid_obj.particle_reference_x_ndarray.shape
        ):
            self._draw_single_orbit(
                index_tuple,
                phase_angles_ndarray,
                orbit_geometry_obj.horizontal_semi_axis_ndarray,
                orbit_geometry_obj.vertical_semi_axis_ndarray,
            )

    def _draw_single_orbit(
        self,
        index_tuple: tuple[int, ...],
        phase_angles_ndarray: np.ndarray,
        horizontal_axes_ndarray: np.ndarray,
        vertical_axes_ndarray: np.ndarray,
    ) -> None:
        """Draw one analytical orbit using the shared premium orbit style.

        Brief:
            Converts orbit semi-axes into a subtle trajectory polyline.

        Args:
            index_tuple: Array index of the current reference particle.
            phase_angles_ndarray: Angular samples around one complete orbit.
            horizontal_axes_ndarray: Horizontal semi-axis values.
            vertical_axes_ndarray: Vertical semi-axis values.

        Returns:
            None.

        Warnings:
            Array shapes must match the configured particle grid.
        """
        simulation_grid_obj = self._require_simulation_grid()
        center_x_float = float(
            simulation_grid_obj.particle_reference_x_ndarray[index_tuple]
        )
        center_z_float = float(
            simulation_grid_obj.particle_reference_z_ndarray[index_tuple]
        )
        orbit_x_ndarray = center_x_float - (
            float(horizontal_axes_ndarray[index_tuple])
            * np.sin(phase_angles_ndarray)
        )
        orbit_z_ndarray = center_z_float + (
            float(vertical_axes_ndarray[index_tuple])
            * np.cos(phase_angles_ndarray)
        )
        self.axes_obj.plot(
            orbit_x_ndarray,
            orbit_z_ndarray,
            color=ORBIT_HEX,
            linewidth=0.75,
            alpha=0.58,
            zorder=1,
        )

    def _create_dynamic_artists(self) -> None:
        """Create the material free surface and instantaneous particles.

        Brief:
            Initializes fixed-style artists updated by the animation timer.

        Args:
            None.

        Returns:
            None.

        Warnings:
            Axes must already be configured.
        """
        self.surface_line_obj, = self.axes_obj.plot(
            [],
            [],
            color=SURFACE_HEX,
            linewidth=2.8,
            label="Material free surface",
            zorder=4,
        )
        self.particle_line_obj, = self.axes_obj.plot(
            [],
            [],
            linestyle="None",
            marker="o",
            markersize=4.6,
            markerfacecolor=PARTICLE_HEX,
            markeredgecolor="#7A5600",
            markeredgewidth=0.55,
            label="Water particles",
            zorder=5,
        )
        self.axes_obj.legend(loc="lower left", frameon=True)

    def update_frame(self, frame_index_int: int) -> None:
        """Update the material surface and particles at one time sample.

        Brief:
            Uses the same displacement field so top particles stay on surface.

        Args:
            frame_index_int: Index of the requested simulation time sample.

        Returns:
            None.

        Warnings:
            Dynamic artists and a simulation grid must already exist.
        """
        wave_input_obj, wave_properties_obj = self._require_wave_case()
        simulation_grid_obj = self._require_simulation_grid()
        if self.surface_line_obj is None or self.particle_line_obj is None:
            raise RuntimeError("Dynamic plot artists are not initialized.")
        time_float = float(
            simulation_grid_obj.time_coordinates_ndarray[frame_index_int]
        )
        surface_coordinates_tuple = (
            calculate_material_free_surface_coordinates(
                simulation_grid_obj.horizontal_coordinates_ndarray,
                time_float,
                wave_input_obj,
                wave_properties_obj,
            )
        )
        particle_state_obj = calculate_particle_state(
            simulation_grid_obj.particle_reference_x_ndarray,
            simulation_grid_obj.particle_reference_z_ndarray,
            time_float,
            wave_input_obj,
            wave_properties_obj,
        )
        self.surface_line_obj.set_data(*surface_coordinates_tuple)
        self.particle_line_obj.set_data(
            particle_state_obj.horizontal_position_ndarray.ravel(),
            particle_state_obj.vertical_position_ndarray.ravel(),
        )
        self.axes_obj.set_title(
            f"Phase-consistent Airy-wave field  •  t = {time_float:.3f} s",
            color=TEXT_HEX,
            fontweight="bold",
        )
        self.canvas_obj.draw_idle()  # type: ignore[no-untyped-call]

    def start_animation(self) -> None:
        """Start or resume timer-driven animation in the Tk event loop.

        Brief:
            Schedules periodic frame updates without blocking the dashboard.

        Args:
            None.

        Returns:
            None.

        Warnings:
            A configured simulation grid is required.
        """
        self._require_simulation_grid()
        if self.is_running_bool:
            return
        self.is_running_bool = True
        self._schedule_next_frame()

    def pause_animation(self) -> None:
        """Pause animation while preserving the current displayed frame.

        Brief:
            Cancels the pending Tk timer without clearing simulation state.

        Args:
            None.

        Returns:
            None.

        Warnings:
            None.
        """
        self.is_running_bool = False
        if self.animation_job_str is not None:
            self.after_cancel(self.animation_job_str)
            self.animation_job_str = None

    def stop_animation(self) -> None:
        """Stop animation and reset the internal frame index.

        Brief:
            Provides deterministic cleanup before loading another wave case.

        Args:
            None.

        Returns:
            None.

        Warnings:
            Existing plot content remains visible until reconfigured.
        """
        self.pause_animation()
        self.current_frame_index_int = 0

    def reset_animation(self) -> None:
        """Return the configured animation to its first time sample.

        Brief:
            Stops playback, redraws time zero, and leaves playback paused.

        Args:
            None.

        Returns:
            None.

        Warnings:
            A configured simulation grid is required.
        """
        self.stop_animation()
        self.update_frame(0)

    def _schedule_next_frame(self) -> None:
        """Advance one frame and schedule the next Tk timer callback.

        Brief:
            Converts the physical period and frame count into playback timing.

        Args:
            None.

        Returns:
            None.

        Warnings:
            This method should only run while animation is active.
        """
        if not self.is_running_bool:
            return
        simulation_grid_obj = self._require_simulation_grid()
        frame_count_int = len(simulation_grid_obj.time_coordinates_ndarray)
        self.update_frame(self.current_frame_index_int)
        self.current_frame_index_int = (
            self.current_frame_index_int + 1
        ) % frame_count_int
        wave_input_obj, _ = self._require_wave_case()
        frame_interval_ms_int = max(
            int(1000.0 * wave_input_obj.wave_period_float / frame_count_int),
            15,
        )
        self.animation_job_str = self.after(
            frame_interval_ms_int,
            self._schedule_next_frame,
        )

    def _require_wave_case(self) -> tuple[WaveInput, WaveProperties]:
        """Return configured wave objects or raise a clear state error.

        Brief:
            Centralizes defensive checks for plot methods needing wave data.

        Args:
            None.

        Returns:
            Tuple containing configured wave input and calculated properties.

        Warnings:
            Raises RuntimeError before the first successful calculation.
        """
        if self.wave_input_obj is None or self.wave_properties_obj is None:
            raise RuntimeError("No wave case has been configured.")
        return self.wave_input_obj, self.wave_properties_obj

    def _require_simulation_grid(self) -> SimulationGrid:
        """Return the configured simulation grid or raise a state error.

        Brief:
            Prevents animation methods from operating before initialization.

        Args:
            None.

        Returns:
            Configured SimulationGrid object.

        Warnings:
            Raises RuntimeError before the first successful calculation.
        """
        if self.simulation_grid_obj is None:
            raise RuntimeError("No simulation grid has been configured.")
        return self.simulation_grid_obj
