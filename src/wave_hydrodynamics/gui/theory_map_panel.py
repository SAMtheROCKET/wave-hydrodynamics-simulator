"""Display the original vector wave-theory applicability map in the GUI."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from wave_hydrodynamics.theory_map import TheoryMapAssessment
from wave_hydrodynamics.theory_map_plot import (
    build_theory_map_figure,
    draw_theory_map,
)


class TheoryMapPanel(ttk.Frame):
    """Show the reconstructed vector map with the current case highlighted."""

    def __init__(
        self,
        parent_widget: tk.Misc,
        show_expand_button_bool: bool = True,
    ) -> None:
        """Initialize the vector chart, summary, and optional expand control.

        Brief:
            Creates an embedded or expanded theory-map viewer.

        Args:
            parent_widget: Parent Tk widget that owns this frame.
            show_expand_button_bool: Whether to show the expand-view button.

        Returns:
            None.

        Warnings:
            The applicability map remains advisory in V1.0.
        """
        super().__init__(parent_widget, padding=8)
        self.latest_assessment_obj: TheoryMapAssessment | None = None
        self.figure_obj = build_theory_map_figure(
            assessment_obj=None,
            figure_size_tuple=(5.2, 5.0),
        )
        self.canvas_obj = FigureCanvasTkAgg(self.figure_obj, master=self)  # type: ignore[no-untyped-call]
        self.canvas_obj.get_tk_widget().pack(fill=tk.BOTH, expand=True)  # type: ignore[no-untyped-call]
        self.summary_variable_obj = tk.StringVar(
            value=(
                "Calculate a wave case to place it on the reconstructed "
                "theory map. V1.0 always solves with Airy theory."
            )
        )
        ttk.Label(
            self,
            textvariable=self.summary_variable_obj,
            wraplength=410,
            justify="center",
        ).pack(fill=tk.X, pady=(8, 4))
        if show_expand_button_bool:
            ttk.Button(
                self,
                text="Open Larger Theory Map",
                command=self.open_expanded_view,
            ).pack(pady=(2, 0))

    def update_assessment(
        self,
        assessment_obj: TheoryMapAssessment,
    ) -> None:
        """Update the vector map and explain solver versus map recommendation.

        Brief:
            Refreshes the chart whenever the user calculates a new wave case.

        Args:
            assessment_obj: Current dimensionless chart assessment.

        Returns:
            None.

        Warnings:
            The mapped region does not automatically switch the V1.0 solver.
        """
        self.latest_assessment_obj = assessment_obj
        self._redraw_chart(assessment_obj)
        inside_text_str = (
            "inside the displayed map range"
            if assessment_obj.is_inside_chart_bool
            else "outside the displayed map range"
        )
        overlap_text_str = (
            " Stream-function applicability also overlaps this point."
            if assessment_obj.stream_function_overlap_bool
            else ""
        )
        self.summary_variable_obj.set(
            f"Current V1.0 solver: {assessment_obj.current_solver_str}\n"
            f"Map position: {assessment_obj.reference_region_str}\n"
            f"d/(gT²) = "
            f"{assessment_obj.relative_depth_coordinate_float:.6g}, "
            f"H/(gT²) = "
            f"{assessment_obj.relative_height_coordinate_float:.6g} "
            f"({inside_text_str}).{overlap_text_str}"
        )

    def _redraw_chart(
        self,
        assessment_obj: TheoryMapAssessment | None,
    ) -> None:
        """Replace the current figure with a freshly rendered vector map.

        Brief:
            Keeps GUI rendering synchronized with the shared plotting engine.

        Args:
            assessment_obj: Current assessment or None for the idle map.

        Returns:
            None.

        Warnings:
            Rebuilding the figure is acceptable for user-triggered updates.
        """
        axes_obj = self.figure_obj.axes[0]
        draw_theory_map(axes_obj, assessment_obj)
        self.figure_obj.subplots_adjust(
            left=0.13,
            right=0.97,
            top=0.93,
            bottom=0.20,
        )
        self.canvas_obj.draw_idle()  # type: ignore[no-untyped-call]

    def open_expanded_view(self) -> None:
        """Open a larger independent window containing the current vector map.

        Brief:
            Lets users inspect the map without permanently widening the GUI.

        Args:
            None.

        Returns:
            None.

        Warnings:
            The expanded view is read-only and advisory.
        """
        expanded_window_obj = tk.Toplevel(self)
        expanded_window_obj.title("Wave Theory Applicability Map")
        expanded_window_obj.geometry("980x860")
        expanded_panel_obj = TheoryMapPanel(
            expanded_window_obj,
            show_expand_button_bool=False,
        )
        expanded_panel_obj.pack(fill=tk.BOTH, expand=True)
        if self.latest_assessment_obj is not None:
            expanded_panel_obj.update_assessment(self.latest_assessment_obj)
