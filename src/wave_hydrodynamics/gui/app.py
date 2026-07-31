"""Build the desktop dashboard for interactive wave calculations."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from wave_hydrodynamics.constants import (
    GRAVITY_ACCELERATION_FLOAT,
    SEAWATER_DENSITY_FLOAT,
)
from wave_hydrodynamics.diagnostics import calculate_theory_diagnostics
from wave_hydrodynamics.gui.formatting import (
    ResultRow,
    build_diagnostic_rows,
    build_property_rows,
)
from wave_hydrodynamics.gui.plot_panel import WavePlotPanel
from wave_hydrodynamics.gui.theory_map_panel import TheoryMapPanel
from wave_hydrodynamics.models import (
    TheoryDiagnostics,
    WaveInput,
    WaveProperties,
)
from wave_hydrodynamics.reporting import (
    build_celerity_report_lines,
    build_diagnostic_report_lines,
    build_dispersion_report_lines,
    build_energy_report_lines,
    build_input_report_lines,
)
from wave_hydrodynamics.theories import WaveTheory, get_wave_theory
from wave_hydrodynamics.theory_map import assess_theory_map_position

APP_BACKGROUND_HEX: str = "#EFF3F8"
PANEL_BACKGROUND_HEX: str = "#F8FAFC"
ACCENT_HEX: str = "#1F4E79"
ACCENT_ACTIVE_HEX: str = "#163A5C"
BANNER_BACKGROUND_HEX: str = "#172033"
BANNER_TEXT_HEX: str = "#F8FAFC"


class WaveSimulatorApp:
    """Coordinate input, calculation, reporting, drawers, and animation."""

    def __init__(self, root_window: tk.Tk) -> None:
        """Initialize application state without starting a calculation.

        Brief:
            Builds an idle single-window dashboard that waits for user action.

        Args:
            root_window: Tk root window that owns the complete application.

        Returns:
            None.

        Warnings:
            The application requires a graphical desktop environment.
        """
        self.root_window = root_window
        self.wave_theory_obj: WaveTheory = get_wave_theory()
        self.latest_wave_input_obj: WaveInput | None = None
        self.latest_wave_properties_obj: WaveProperties | None = None
        self.latest_diagnostics_obj: TheoryDiagnostics | None = None
        self.input_variables_dict: dict[str, tk.StringVar] = {}
        self.status_variable_obj = tk.StringVar(
            value="Ready. Enter parameters and select Calculate and Simulate."
        )
        self.regime_variable_obj = tk.StringVar(
            value="WATER-DEPTH REGIME WILL APPEAR HERE AFTER CALCULATION"
        )
        self.is_drawer_visible_bool = False
        self._configure_window()
        self._configure_styles()
        self._build_layout()
        self._load_default_inputs()

    def _configure_window(self) -> None:
        """Configure the main application window dimensions and title.

        Brief:
            Establishes a resizable desktop workspace with an optional
            side drawer.

        Args:
            None.

        Returns:
            None.

        Warnings:
            Initial geometry may be constrained by smaller displays.
        """
        self.root_window.title(
            "Wave Hydrodynamics Simulator - Engineering Dashboard"
        )
        self.root_window.geometry("1500x880")
        self.root_window.minsize(1120, 720)
        self.root_window.configure(background=APP_BACKGROUND_HEX)
        self.root_window.columnconfigure(1, weight=1)
        self.root_window.rowconfigure(0, weight=1)

    def _configure_styles(self) -> None:
        """Configure restrained typography and spacing for a premium UI.

        Brief:
            Applies a consistent visual hierarchy without decorative clutter.

        Args:
            None.

        Returns:
            None.

        Warnings:
            Native widget rendering still varies slightly by operating system.
        """
        style_obj = ttk.Style(self.root_window)
        if "clam" in style_obj.theme_names():
            style_obj.theme_use("clam")
        style_obj.configure("TFrame", background=PANEL_BACKGROUND_HEX)
        style_obj.configure("TLabel", background=PANEL_BACKGROUND_HEX)
        style_obj.configure("Title.TLabel", font=("Segoe UI", 17, "bold"))
        style_obj.configure("Section.TLabel", font=("Segoe UI", 11, "bold"))
        style_obj.configure("Status.TLabel", font=("Segoe UI", 10, "bold"))
        style_obj.configure(
            "Accent.TButton",
            background=ACCENT_HEX,
            foreground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            padding=(10, 8),
        )
        style_obj.map(
            "Accent.TButton",
            background=[("active", ACCENT_ACTIVE_HEX)],
        )

    def _build_layout(self) -> None:
        """Build controls, simulation, regime banner, and hidden drawer.

        Brief:
            Keeps detailed results optional so the animation gets full space.

        Args:
            None.

        Returns:
            None.

        Warnings:
            The drawer is intentionally hidden at application startup.
        """
        control_frame_obj = self._build_control_panel()
        control_frame_obj.grid(row=0, column=0, sticky="ns", padx=10, pady=10)
        workspace_frame_obj = ttk.Frame(self.root_window)
        workspace_frame_obj.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(0, 10),
            pady=10,
        )
        workspace_frame_obj.columnconfigure(0, weight=1)
        workspace_frame_obj.rowconfigure(0, weight=1)
        self.plot_panel_obj = WavePlotPanel(workspace_frame_obj)
        self.plot_panel_obj.grid(row=0, column=0, sticky="nsew")
        self._build_regime_banner(workspace_frame_obj)
        self.drawer_frame_obj = self._build_optional_drawer()
        self.drawer_frame_obj.grid(
            row=0,
            column=2,
            sticky="nsew",
            padx=(0, 10),
            pady=10,
        )
        self.drawer_frame_obj.grid_remove()

    def _build_control_panel(self) -> ttk.Frame:
        """Build physical input fields and all primary dashboard controls.

        Brief:
            Provides calculation, playback, view, and export actions.

        Args:
            None.

        Returns:
            Configured control-panel frame.

        Warnings:
            Entry values are validated only when calculation is requested.
        """
        control_frame_obj = ttk.Frame(self.root_window, padding=14)
        ttk.Label(
            control_frame_obj,
            text="Wave Hydrodynamics\nSimulator",
            style="Title.TLabel",
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 18))
        input_specs_list = [
            ("water_depth", "Water depth", "m"),
            ("wave_height", "Wave height", "m"),
            ("wave_period", "Wave period", "s"),
            ("gravity", "Gravity", "m/s²"),
            ("density", "Water density", "kg/m³"),
        ]
        for row_index_int, input_spec_tuple in enumerate(
            input_specs_list,
            start=1,
        ):
            self._add_input_row(
                control_frame_obj,
                row_index_int,
                *input_spec_tuple,
            )
        self._add_control_buttons(control_frame_obj, row_index_int=7)
        self._add_status_section(control_frame_obj, row_index_int=13)
        return control_frame_obj

    def _add_input_row(
        self,
        parent_frame_obj: ttk.Frame,
        row_index_int: int,
        field_name_str: str,
        field_label_str: str,
        unit_str: str,
    ) -> None:
        """Add one labelled physical input field to the control panel.

        Brief:
            Centralizes entry creation and variable storage for later parsing.

        Args:
            parent_frame_obj: Frame receiving the input widgets.
            row_index_int: Grid row index for the new field.
            field_name_str: Stable internal key for the input value.
            field_label_str: Human-readable physical quantity label.
            unit_str: Display unit for the physical quantity.

        Returns:
            None.

        Warnings:
            Entry text remains unvalidated until calculation.
        """
        ttk.Label(
            parent_frame_obj,
            text=f"{field_label_str} ({unit_str})",
        ).grid(row=row_index_int, column=0, sticky="w", pady=6)
        value_variable_obj = tk.StringVar()
        self.input_variables_dict[field_name_str] = value_variable_obj
        ttk.Entry(
            parent_frame_obj,
            textvariable=value_variable_obj,
            width=16,
        ).grid(row=row_index_int, column=1, sticky="ew", padx=(10, 0))

    def _add_control_buttons(
        self,
        parent_frame_obj: ttk.Frame,
        row_index_int: int,
    ) -> None:
        """Add calculation, playback, optional-view, and export controls.

        Brief:
            Keeps the main action visually dominant and secondary views hidden.

        Args:
            parent_frame_obj: Frame receiving the control buttons.
            row_index_int: Starting grid row for the control group.

        Returns:
            None.

        Warnings:
            Playback controls require a successful calculation first.
        """
        ttk.Button(
            parent_frame_obj,
            text="Calculate and Simulate",
            style="Accent.TButton",
            command=self.calculate_and_simulate,
        ).grid(
            row=row_index_int,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(18, 6),
        )
        self._add_playback_buttons(parent_frame_obj, row_index_int + 1)
        self._add_view_buttons(parent_frame_obj, row_index_int + 2)
        self._add_export_button(parent_frame_obj, row_index_int + 3)

    def _add_playback_buttons(
        self,
        parent_frame_obj: ttk.Frame,
        row_index_int: int,
    ) -> None:
        """Add pause/resume and reset controls for the embedded animation.

        Brief:
            Separates playback controls from calculation and view actions.

        Args:
            parent_frame_obj: Frame receiving the playback buttons.
            row_index_int: Grid row for the playback control pair.

        Returns:
            None.

        Warnings:
            Buttons have no effect before a successful calculation.
        """
        self.pause_button_obj = ttk.Button(
            parent_frame_obj,
            text="Pause",
            command=self.toggle_pause,
        )
        self.pause_button_obj.grid(
            row=row_index_int,
            column=0,
            sticky="ew",
            pady=5,
        )
        ttk.Button(
            parent_frame_obj,
            text="Reset animation",
            command=self.reset_animation,
        ).grid(
            row=row_index_int,
            column=1,
            sticky="ew",
            padx=(8, 0),
            pady=5,
        )

    def _add_view_buttons(
        self,
        parent_frame_obj: ttk.Frame,
        row_index_int: int,
    ) -> None:
        """Add buttons that open optional result and theory-map drawer views.

        Brief:
            Keeps detailed information hidden until the user requests it.

        Args:
            parent_frame_obj: Frame receiving the view buttons.
            row_index_int: Grid row for the optional-view controls.

        Returns:
            None.

        Warnings:
            Tables remain empty until the first successful calculation.
        """
        ttk.Button(
            parent_frame_obj,
            text="Results & diagnostics",
            command=lambda: self.show_drawer_tab(0),
        ).grid(row=row_index_int, column=0, sticky="ew", pady=5)
        ttk.Button(
            parent_frame_obj,
            text="Wave theory map",
            command=lambda: self.show_drawer_tab(2),
        ).grid(
            row=row_index_int,
            column=1,
            sticky="ew",
            padx=(8, 0),
            pady=5,
        )

    def _add_export_button(
        self,
        parent_frame_obj: ttk.Frame,
        row_index_int: int,
    ) -> None:
        """Add the text-report export button to the control panel.

        Brief:
            Keeps report export discoverable and separate from visualization.

        Args:
            parent_frame_obj: Frame receiving the export button.
            row_index_int: Grid row for the export action.

        Returns:
            None.

        Warnings:
            Export requires a successfully calculated wave case.
        """
        ttk.Button(
            parent_frame_obj,
            text="Save text report",
            command=self.save_text_report,
        ).grid(
            row=row_index_int,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=5,
        )

    def _add_status_section(
        self,
        parent_frame_obj: ttk.Frame,
        row_index_int: int,
    ) -> None:
        """Add a persistent application-status area below the controls.

        Brief:
            Gives calculations, playback, drawer, and export actions feedback.

        Args:
            parent_frame_obj: Frame receiving the status widgets.
            row_index_int: Starting grid row for the status section.

        Returns:
            None.

        Warnings:
            Long status messages are wrapped to the panel width.
        """
        ttk.Separator(parent_frame_obj).grid(
            row=row_index_int,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=14,
        )
        ttk.Label(
            parent_frame_obj,
            text="Application status",
            style="Section.TLabel",
        ).grid(row=row_index_int + 1, column=0, columnspan=2, sticky="w")
        ttk.Label(
            parent_frame_obj,
            textvariable=self.status_variable_obj,
            wraplength=275,
        ).grid(
            row=row_index_int + 2,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(6, 0),
        )

    def _build_regime_banner(self, parent_frame_obj: ttk.Frame) -> None:
        """Build the bottom-centered water-depth regime banner.

        Brief:
            Moves the shallow/intermediate/deep classification out of results.

        Args:
            parent_frame_obj: Central workspace containing the simulation.

        Returns:
            None.

        Warnings:
            The banner remains in an idle state before calculation.
        """
        banner_label_obj = tk.Label(
            parent_frame_obj,
            textvariable=self.regime_variable_obj,
            background=BANNER_BACKGROUND_HEX,
            foreground=BANNER_TEXT_HEX,
            font=("Segoe UI", 11, "bold"),
            padx=18,
            pady=9,
        )
        banner_label_obj.grid(row=1, column=0, sticky="ew", pady=(8, 0))

    def _build_optional_drawer(self) -> ttk.Frame:
        """Build the right-side drawer that is hidden until explicitly opened.

        Brief:
            Hosts results, diagnostics, and theory map in a compact notebook.

        Args:
            None.

        Returns:
            Configured drawer frame.

        Warnings:
            The frame is hidden by the caller after construction.
        """
        drawer_frame_obj = ttk.Frame(self.root_window, padding=8, width=470)
        drawer_frame_obj.grid_propagate(False)
        header_frame_obj = ttk.Frame(drawer_frame_obj)
        header_frame_obj.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(
            header_frame_obj,
            text="Engineering details",
            style="Section.TLabel",
        ).pack(side=tk.LEFT)
        ttk.Button(
            header_frame_obj,
            text="Close",
            command=self.hide_drawer,
        ).pack(side=tk.RIGHT)
        self.drawer_notebook_obj = ttk.Notebook(drawer_frame_obj)
        self.drawer_notebook_obj.pack(fill=tk.BOTH, expand=True)
        self._add_result_tabs(self.drawer_notebook_obj)
        return drawer_frame_obj

    def _add_result_tabs(self, notebook_obj: ttk.Notebook) -> None:
        """Add result, diagnostic, and theory-map tabs to the optional drawer.

        Brief:
            Centralizes all secondary information in one expandable area.

        Args:
            notebook_obj: Notebook receiving the three view tabs.

        Returns:
            None.

        Warnings:
            Result tables are read-only display widgets.
        """
        result_frame_obj = ttk.Frame(notebook_obj, padding=8)
        diagnostic_frame_obj = ttk.Frame(notebook_obj, padding=8)
        theory_map_frame_obj = ttk.Frame(notebook_obj, padding=0)
        notebook_obj.add(result_frame_obj, text="Results")
        notebook_obj.add(diagnostic_frame_obj, text="Diagnostics")
        notebook_obj.add(theory_map_frame_obj, text="Theory Map")
        self.result_tree_obj = self._build_result_tree(result_frame_obj)
        self.diagnostic_tree_obj = self._build_result_tree(
            diagnostic_frame_obj
        )
        self.diagnostic_message_obj = tk.Text(
            diagnostic_frame_obj,
            height=8,
            wrap="word",
        )
        self.diagnostic_message_obj.pack(fill=tk.X, pady=(8, 0))
        self.diagnostic_message_obj.configure(state="disabled")
        self.theory_map_panel_obj = TheoryMapPanel(theory_map_frame_obj)
        self.theory_map_panel_obj.pack(fill=tk.BOTH, expand=True)

    def _build_result_tree(self, parent_widget: tk.Misc) -> ttk.Treeview:
        """Build one reusable three-column read-only engineering result table.

        Brief:
            Creates a quantity, value, and unit table with vertical scrolling.

        Args:
            parent_widget: Parent widget receiving the result table.

        Returns:
            Configured Treeview widget.

        Warnings:
            Column widths are optimized for the expandable desktop drawer.
        """
        tree_container_obj = ttk.Frame(parent_widget)
        tree_container_obj.pack(fill=tk.BOTH, expand=True)
        tree_obj = ttk.Treeview(
            tree_container_obj,
            columns=("quantity", "value", "unit"),
            show="headings",
        )
        tree_obj.heading("quantity", text="Quantity")
        tree_obj.heading("value", text="Value")
        tree_obj.heading("unit", text="Unit")
        tree_obj.column("quantity", width=250, anchor="w")
        tree_obj.column("value", width=120, anchor="e")
        tree_obj.column("unit", width=75, anchor="center")
        scrollbar_obj = ttk.Scrollbar(
            tree_container_obj,
            orient=tk.VERTICAL,
            command=tree_obj.yview,
        )
        tree_obj.configure(yscrollcommand=scrollbar_obj.set)
        tree_obj.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_obj.pack(side=tk.RIGHT, fill=tk.Y)
        return tree_obj

    def _load_default_inputs(self) -> None:
        """Load the historical MATLAB demonstration case without calculating.

        Brief:
            Makes the old example reproducible while leaving startup
            fully idle.

        Args:
            None.

        Returns:
            None.

        Warnings:
            Defaults are illustrative rather than a design recommendation.
        """
        default_values_dict = {
            "water_depth": "12.0",
            "wave_height": "3.0",
            "wave_period": "6.0",
            "gravity": str(GRAVITY_ACCELERATION_FLOAT),
            "density": str(SEAWATER_DENSITY_FLOAT),
        }
        for field_name_str, value_str in default_values_dict.items():
            self.input_variables_dict[field_name_str].set(value_str)

    def _read_wave_input(self) -> WaveInput:
        """Parse current GUI entry values into the typed physical input model.

        Brief:
            Converts user-entered strings into explicit floating-point inputs.

        Args:
            None.

        Returns:
            WaveInput object representing the current dashboard case.

        Warnings:
            Raises ValueError when any field is not numeric.
        """
        try:
            return WaveInput(
                water_depth_float=float(
                    self.input_variables_dict["water_depth"].get()
                ),
                wave_height_float=float(
                    self.input_variables_dict["wave_height"].get()
                ),
                wave_period_float=float(
                    self.input_variables_dict["wave_period"].get()
                ),
                gravity_acceleration_float=float(
                    self.input_variables_dict["gravity"].get()
                ),
                water_density_float=float(
                    self.input_variables_dict["density"].get()
                ),
            )
        except ValueError as error_obj:
            raise ValueError(
                "All physical input fields must contain numeric values."
            ) from error_obj

    def calculate_and_simulate(self) -> None:
        """Calculate the case, update optional details, and start animation.

        Brief:
            Runs the complete workflow only after explicit user interaction.

        Args:
            None.

        Returns:
            None.

        Warnings:
            Invalid inputs are reported without replacing prior results.
        """
        try:
            wave_input_obj = self._read_wave_input()
            wave_properties_obj = (
                self.wave_theory_obj.calculate_wave_properties(
                    wave_input_obj
                )
            )
            diagnostics_obj = calculate_theory_diagnostics(
                wave_input_obj,
                wave_properties_obj,
            )
        except (ValueError, RuntimeError) as error_obj:
            messagebox.showerror("Invalid wave input", str(error_obj))
            self.status_variable_obj.set(f"Calculation failed: {error_obj}")
            return
        self._store_latest_state(
            wave_input_obj,
            wave_properties_obj,
            diagnostics_obj,
        )
        self._refresh_secondary_views(
            wave_input_obj,
            wave_properties_obj,
            diagnostics_obj,
        )
        self.plot_panel_obj.configure_wave_case(
            wave_input_obj,
            wave_properties_obj,
            self.wave_theory_obj,
        )
        self.pause_button_obj.configure(text="Pause")
        self._update_regime_banner(wave_properties_obj)
        self.status_variable_obj.set(
            f"Calculated successfully: "
            f"{diagnostics_obj.applicability_status_str}"
        )

    def _store_latest_state(
        self,
        wave_input_obj: WaveInput,
        wave_properties_obj: WaveProperties,
        diagnostics_obj: TheoryDiagnostics,
    ) -> None:
        """Store the latest successful wave case for later user actions.

        Brief:
            Keeps playback, drawer, and export methods independent of parsing.

        Args:
            wave_input_obj: Validated wave inputs.
            wave_properties_obj: Calculated wave properties.
            diagnostics_obj: Calculated applicability diagnostics.

        Returns:
            None.

        Warnings:
            Existing successful state is intentionally replaced.
        """
        self.latest_wave_input_obj = wave_input_obj
        self.latest_wave_properties_obj = wave_properties_obj
        self.latest_diagnostics_obj = diagnostics_obj

    def _refresh_secondary_views(
        self,
        wave_input_obj: WaveInput,
        wave_properties_obj: WaveProperties,
        diagnostics_obj: TheoryDiagnostics,
    ) -> None:
        """Refresh hidden result, diagnostic, and theory-map views.

        Brief:
            Keeps optional drawers current without forcing them open.

        Args:
            wave_input_obj: Validated wave inputs.
            wave_properties_obj: Calculated wave properties.
            diagnostics_obj: Calculated applicability diagnostics.

        Returns:
            None.

        Warnings:
            The drawer remains in its current visible or hidden state.
        """
        self._populate_result_tree(
            self.result_tree_obj,
            build_property_rows(wave_properties_obj),
        )
        self._populate_result_tree(
            self.diagnostic_tree_obj,
            build_diagnostic_rows(diagnostics_obj),
        )
        self._update_diagnostic_message(diagnostics_obj)
        self.theory_map_panel_obj.update_assessment(
            assess_theory_map_position(
                wave_input_obj,
                self.wave_theory_obj.theory_name_str,
            )
        )

    def _update_regime_banner(
        self,
        wave_properties_obj: WaveProperties,
    ) -> None:
        """Update the bottom-centered depth-regime banner after calculation.

        Brief:
            Presents the shallow/intermediate/deep classification clearly.

        Args:
            wave_properties_obj: Calculated finite-depth wave properties.

        Returns:
            None.

        Warnings:
            Classification follows configured relative-depth thresholds.
        """
        regime_text_str = wave_properties_obj.water_depth_regime_str.upper()
        self.regime_variable_obj.set(
            f"{regime_text_str}  •  d/L = "
            f"{wave_properties_obj.relative_depth_float:.5f}"
        )

    def show_drawer_tab(self, tab_index_int: int) -> None:
        """Show the optional drawer and select the requested information tab.

        Brief:
            Gives users on-demand access to results or the theory map.

        Args:
            tab_index_int: Notebook tab index to select after opening.

        Returns:
            None.

        Warnings:
            Tabs may contain placeholders before the first calculation.
        """
        if not self.is_drawer_visible_bool:
            self.drawer_frame_obj.grid()
            self.is_drawer_visible_bool = True
        self.drawer_notebook_obj.select(tab_index_int)  # type: ignore[no-untyped-call]
        self.status_variable_obj.set("Engineering details drawer opened.")

    def hide_drawer(self) -> None:
        """Hide the optional right-side drawer and restore simulation space.

        Brief:
            Returns the dashboard to an uncluttered animation-first layout.

        Args:
            None.

        Returns:
            None.

        Warnings:
            Drawer contents remain available and are not cleared.
        """
        self.drawer_frame_obj.grid_remove()
        self.is_drawer_visible_bool = False
        self.status_variable_obj.set("Engineering details drawer closed.")

    def _populate_result_tree(
        self,
        tree_obj: ttk.Treeview,
        result_rows_list: list[ResultRow],
    ) -> None:
        """Replace all rows in one result table with newly calculated values.

        Brief:
            Keeps GUI table refresh logic independent of physics calculations.

        Args:
            tree_obj: Treeview table to refresh.
            result_rows_list: Formatted quantity, value, and unit rows.

        Returns:
            None.

        Warnings:
            Existing table rows are removed.
        """
        for child_item_str in tree_obj.get_children():
            tree_obj.delete(child_item_str)
        for result_row_tuple in result_rows_list:
            tree_obj.insert("", tk.END, values=result_row_tuple)

    def _update_diagnostic_message(
        self,
        diagnostics_obj: TheoryDiagnostics,
    ) -> None:
        """Display the theory-applicability status and explanatory advisory.

        Brief:
            Makes numerical screening results easier to interpret.

        Args:
            diagnostics_obj: Calculated theory-applicability diagnostics.

        Returns:
            None.

        Warnings:
            The message is an engineering advisory, not design-code approval.
        """
        message_str = (
            f"Status: {diagnostics_obj.applicability_status_str}\n\n"
            f"{diagnostics_obj.applicability_message_str}\n\n"
            "These checks screen the suitability of first-order Airy theory. "
            "They do not replace project-specific design criteria."
        )
        self.diagnostic_message_obj.configure(state="normal")
        self.diagnostic_message_obj.delete("1.0", tk.END)
        self.diagnostic_message_obj.insert("1.0", message_str)
        self.diagnostic_message_obj.configure(state="disabled")

    def toggle_pause(self) -> None:
        """Pause or resume the embedded animation using the current state.

        Brief:
            Controls playback without recalculating the physics.

        Args:
            None.

        Returns:
            None.

        Warnings:
            The control is ignored before a successful calculation.
        """
        if self.latest_wave_properties_obj is None:
            return
        if self.plot_panel_obj.is_running_bool:
            self.plot_panel_obj.pause_animation()
            self.pause_button_obj.configure(text="Resume")
            self.status_variable_obj.set("Animation paused.")
        else:
            self.plot_panel_obj.start_animation()
            self.pause_button_obj.configure(text="Pause")
            self.status_variable_obj.set("Animation running.")

    def reset_animation(self) -> None:
        """Reset the configured simulation to time zero and pause playback.

        Brief:
            Gives users a deterministic reference frame for visual inspection.

        Args:
            None.

        Returns:
            None.

        Warnings:
            The control is ignored before a successful calculation.
        """
        if self.latest_wave_properties_obj is None:
            return
        self.plot_panel_obj.reset_animation()
        self.pause_button_obj.configure(text="Resume")
        self.status_variable_obj.set("Animation reset to time zero.")

    def save_text_report(self) -> None:
        """Save the latest report to a user-selected text file.

        Brief:
            Exports the same calculations available in the command-line report.

        Args:
            None.

        Returns:
            None.

        Warnings:
            A successful calculation is required before report export.
        """
        required_objects_tuple = (
            self.latest_wave_input_obj,
            self.latest_wave_properties_obj,
            self.latest_diagnostics_obj,
        )
        missing_state_bool = any(
            required_obj is None
            for required_obj in required_objects_tuple
        )
        if missing_state_bool:
            messagebox.showinfo(
                "No calculated case",
                "Calculate a wave case before saving a report.",
            )
            return
        output_path_str = filedialog.asksaveasfilename(
            title="Save wave hydrodynamics report",
            defaultextension=".txt",
            filetypes=[("Text report", "*.txt"), ("All files", "*.*")],
        )
        if not output_path_str:
            return
        Path(output_path_str).write_text(
            self._build_report_text(),
            encoding="utf-8",
        )
        self.status_variable_obj.set(f"Report saved: {output_path_str}")

    def _build_report_text(self) -> str:
        """Build a complete plain-text report from the latest calculated state.

        Brief:
            Reuses report sections without redirecting terminal output.

        Args:
            None.

        Returns:
            Complete engineering report as a Unicode string.

        Warnings:
            Raises RuntimeError when no complete calculated state exists.
        """
        wave_input_obj = self.latest_wave_input_obj
        wave_properties_obj = self.latest_wave_properties_obj
        diagnostics_obj = self.latest_diagnostics_obj
        if (
            wave_input_obj is None
            or wave_properties_obj is None
            or diagnostics_obj is None
        ):
            raise RuntimeError(
                "No complete calculated wave case is available."
            )
        report_lines_list = [
            "=" * 72,
            "REGULAR WAVE HYDRODYNAMICS REPORT",
            "=" * 72,
            *build_input_report_lines(wave_input_obj),
            "-" * 72,
            *build_dispersion_report_lines(wave_properties_obj),
            *build_celerity_report_lines(wave_properties_obj),
            *build_energy_report_lines(wave_properties_obj),
            "-" * 72,
            *build_diagnostic_report_lines(diagnostics_obj),
            "=" * 72,
        ]
        return "\n".join(report_lines_list) + "\n"


def launch_gui() -> None:
    """Create the Tk root window and run the desktop application event loop.

    Brief:
        Provides the public entry point for launching the desktop application.

    Args:
        None.

    Returns:
        None.

    Warnings:
        The call blocks until the desktop application window is closed.
    """
    root_window_obj = tk.Tk()
    WaveSimulatorApp(root_window_obj)
    root_window_obj.mainloop()
