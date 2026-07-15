# Wave Hydrodynamics Simulator - WHS V1.0

An interactive Python engineering application for calculating finite-depth
regular-wave properties and visualizing phase-consistent underwater particle
motion using corrected first-order Airy wave theory.

The project modernizes an original MATLAB coursework-inspired simulator into a
modular, tested, object-oriented Python codebase with an integrated desktop GUI,
engineering diagnostics, command-line execution, and traceable legacy source
references.

## Application Preview

![Desktop GUI preview][gui-preview]

![Working simulator demonstration][demo-gif]

> **Before the first public V1.0 push:** the repository currently includes
> intentional placeholder media at `docs/assets/gui_preview.png` and
> `docs/assets/demo.gif`. Replace those two files with the final screenshot and
> short working GIF while keeping the same filenames, and the README will update
> automatically without any Markdown changes.

## Live Browser Dashboard

V1.0 also includes a dependency-free static browser dashboard under `docs/` so
that visitors can test the Airy-wave calculator and animation directly through
GitHub Pages without installing Python.

After publishing the repository, enable GitHub Pages from:

```text
Repository Settings
→ Pages
→ Build and deployment
→ Deploy from a branch
→ Branch: main
→ Folder: /docs
```

The live site will then use a URL similar to:

```text
https://<YOUR_GITHUB_USERNAME>.github.io/wave-hydrodynamics-simulator/
```

The browser dashboard uses a small JavaScript implementation of the same V1.0
Airy-wave equations. Numerical parity tests are included so the browser solver
can be checked against the Python reference cases. Detailed deployment steps are
in [`docs/HOSTING_GITHUB_PAGES.md`](docs/HOSTING_GITHUB_PAGES.md).

## Project Purpose

* Calculate physically meaningful regular-wave parameters from water depth,
  wave height, wave period, gravity, and water density.
* Solve the finite-depth dispersion relation numerically instead of assuming a
  deep-water wavelength.
* Visualize the propagating free surface together with phase-consistent water
  particle motion throughout the water column.
* Report wave celerity, group velocity, energy density, energy flux, shoaling,
  and equivalent deep-water quantities using corrected units.
* Screen first-order Airy theory using steepness, relative wave height, Ursell
  number, and wave-breaking diagnostics.
* Preserve the original MATLAB implementation as a documented engineering
  reference while providing a cleaner foundation for future nonlinear,
  irregular-wave, and force-calculation modules.
* Provide a static GitHub Pages dashboard for zero-install browser testing.

## What V1.0 Includes

### Interactive desktop GUI

The main application opens as an idle, single-window engineering dashboard.
Nothing is calculated or animated until the user selects
**Calculate and Simulate**.

The primary workspace contains:

* editable physical input fields;
* an explicit **Calculate and Simulate** action;
* an embedded Matplotlib wave and particle animation;
* a bottom-centered shallow / intermediate / deep-water regime banner;
* Pause / Resume and Reset controls;
* plain-text engineering report export.

Detailed information is intentionally hidden by default. The user can open an
optional right-side drawer containing:

* calculated numerical results;
* engineering diagnostics and applicability messages;
* a wave-theory validity map with the current user case highlighted;
* an expanded theory-map view for closer inspection.

The default input fields reproduce the historical MATLAB demonstration case,
but the application waits for the user to start the calculation:

```text
Water depth   = 12.0 m
Wave height   = 3.0 m
Wave period   = 6.0 s
Gravity       = 9.81 m/s²
Water density = 1020.0 kg/m³
```

### Corrected physics

V1.0 includes:

* finite-depth dispersion relation solving;
* local and deep-water wavelength;
* angular frequency and wave number;
* phase and group celerity;
* water-depth regime classification;
* potential, kinetic, and total mean wave energy density;
* wave energy flux per unit crest width;
* shoaling coefficient and equivalent deep-water wave height;
* analytical particle-orbit geometry;
* phase-consistent particle displacement;
* a material free-surface visualization using the same displacement field as
  the top reference particles, keeping those particles attached to the surface;
* horizontal and vertical particle velocity;
* horizontal and vertical particle acceleration;
* first-order dynamic pressure fluctuation;
* second-order Stokes-drift diagnostic;
* wave steepness, relative wave height, and Ursell number;
* Miche-type and depth-limited breaking screening;
* dimensionless theory-map coordinates `d/(gT^2)` and `H/(gT^2)`;
* an original vector wave-theory applicability map with the current case
  plotted directly in physical dimensionless coordinates;
* an approximate chart-region label that is shown separately from the
  current V1.0 Airy solver.

See [`PHYSICS_NOTES.md`](PHYSICS_NOTES.md) for equations, assumptions, and
model limitations.

## Repository Overview

This repository separates the numerical wave-physics engine from the user
interfaces so that the same calculations can be used from the desktop GUI,
command line, tests, or future APIs.

Typical workflow:

1. Install the project environment.
2. Launch the desktop GUI.
3. Enter or modify the physical wave parameters.
4. Select **Calculate and Simulate**.
5. Review the live wave and particle animation.
6. Read the bottom-centered water-depth regime classification.
7. Open **Results & diagnostics** only when detailed values are needed.
8. Open **Wave theory map** to inspect the highlighted validity-chart point.
9. Export a text report when required.
10. Run tests and static checks before committing changes.

## Repository Structure

```text
root_dir/
├── app.py
├── main.py
├── pyproject.toml
├── README.md
├── PHYSICS_NOTES.md
├── CODE_STANDARDS.md
├── MATLAB_TRANSLATION_NOTES.md
├── ACKNOWLEDGEMENTS.md
├── examples/
│   └── example_case_output.txt
├── legacy_matlab_reference/
│   ├── Wave_Parameters_FULL.m
│   ├── WPS_script.m
│   ├── WPS.m
│   └── WPS2.m
├── src/
│   └── wave_hydrodynamics/
│       ├── constants.py
│       ├── models.py
│       ├── validation.py
│       ├── dispersion.py
│       ├── hyperbolic.py
│       ├── properties.py
│       ├── diagnostics.py
│       ├── kinematics.py
│       ├── grid.py
│       ├── wave_base.py
│       ├── visualization.py
│       ├── reporting.py
│       ├── theory_map.py
│       ├── theory_map_plot.py
│       └── gui/
│           ├── app.py
│           ├── formatting.py
│           ├── plot_panel.py
│           └── theory_map_panel.py
├── docs/
│   ├── index.html
│   ├── styles.css
│   ├── app.mjs
│   ├── physics.mjs
│   ├── THEORY_MAP_METHOD.md
│   ├── VALIDATION_CASES.md
│   ├── HOSTING_GITHUB_PAGES.md
│   └── assets/
│       ├── wave_theory_validity_map.svg
│       ├── gui_preview.png
│       └── demo.gif
├── scripts/
│   └── generate_theory_map.py
└── tests/
    ├── test_wave_properties.py
    ├── test_kinematics.py
    ├── test_gui_formatting.py
    ├── test_theory_map.py
    ├── test_reference_validation_cases.py
    └── web_physics.test.mjs
```

## Setting Up the Project

The recommended setup uses `uv` on Windows.

Start by cloning the repository:

```powershell
git clone <repository-url>
cd <repository-name>  # this path is called `root_dir`
```

### Install `uv`

```powershell
winget install --id=astral-sh.uv -e
```

### Create the environment and install dependencies

```powershell
uv sync
```

The project requires Python 3.11 or newer.

### Verify Tkinter availability

The desktop GUI uses Python's Tk interface. You can verify that it is available
with:

```powershell
uv run python -m tkinter
```

A small Tk test window should open.

## Running the Browser Dashboard Locally

The browser dashboard is a static site. A local web server is recommended
because ES modules are not intended to be opened directly through a `file://`
URL.

From `root_dir`, run:

```powershell
uv run python -m http.server 8000 --directory docs
```

Then open:

```text
http://localhost:8000
```

No browser-side installation or backend server is required after deployment.

## Running the Application

### Desktop GUI - recommended

Launch the complete interactive dashboard:

```powershell
uv run python app.py
```

The GUI starts in an idle state. Enter or edit the values and select
**Calculate and Simulate** to begin the calculation and animation. Results,
diagnostics, and the wave-theory map remain hidden until the corresponding
view button is selected.

### Command-line mode

Run the historical example case and print the engineering report:

```powershell
uv run python main.py --no-animation
```

Run a custom case:

```powershell
uv run python main.py \
  --depth 20 \
  --height 2.5 \
  --period 8
```

Run the command-line calculation and open a standalone animation window:

```powershell
uv run python main.py
```

Save a GIF without opening an animation window:

```powershell
uv run python main.py \
  --save-gif outputs/wave.gif \
  --no-animation
```

## Outputs

V1.0 can produce:

* live wave and particle animation inside the desktop GUI;
* a bottom-centered water-depth regime classification;
* on-demand calculated result tables;
* theory-applicability and breaking-screening diagnostics;
* an on-demand theory-validity reference map with the current case highlighted;
* an expanded chart view for close inspection;
* exported plain-text engineering reports;
* terminal reports from the command-line interface;
* optional GIF animations from the command-line interface.

The application does not require an external data file or `config.toml` in
V1.0 because the physical simulation inputs are entered directly by the user.
Configuration files can be introduced later when batch studies, spectra,
bathymetry, or scenario libraries are added.

## Wave-Theory Applicability Map

![Original vector wave-theory applicability map][theory-map]

The GUI evaluates:

```text
d / (g*T^2)
H / (g*T^2)
```

and plots the current user case directly in those logarithmic physical
coordinates. The map is generated programmatically with Matplotlib; the
repository does **not** bundle or display the scanned textbook figure used as
an initial reference during development.

The source lineage is cited as follows:

* Le Méhauté, B. (1976), *An Introduction to Hydrodynamics and Water
  Waves*, Springer-Verlag. DOI: `10.1007/978-3-642-85567-2`.
* Sundar, V. (2016), *Ocean Wave Mechanics: Applications in Marine
  Structures*, John Wiley & Sons / Athena Academic, Chapter 5, Fig. 5.2.
  DOI: `10.1002/9781119241652`.

The original vector reconstruction combines equation-derived boundaries with
a small number of independently digitized log-log reference points. The
reconstruction method and provenance are documented in
[`docs/THEORY_MAP_METHOD.md`](docs/THEORY_MAP_METHOD.md).

The chart currently distinguishes the **solver being used** from the
**applicability region in which the point falls**. V1.0 always solves the wave
field using first-order Airy / linear wave theory. A point falling in a Stokes,
cnoidal, or stream-function region is therefore a warning and future-solver
recommendation, not an automatic model switch.

Regenerate the repository SVG with:

```powershell
uv run python scripts/generate_theory_map.py
```

The displayed region label is an engineering interpretation aid rather than a
universal theory-selection rule or design standard.

## Deep-Water Wave Base: Exact Physics vs Engineering Convention

In deep water, particle orbital motion decays rapidly with depth but does not
become mathematically zero at exactly one-half wavelength. In the deep-water
limit, orbital amplitude decays approximately as `exp(k*z)`. At `z = -L/2`,
the remaining amplitude is approximately `exp(-pi)`, or about 4.3 percent of
the surface amplitude.

V1.0 therefore makes an explicit distinction:

* the analytical Airy solver remains continuous through the full physical water
  column and does **not** force motion to zero at `L/2`;
* the desktop and browser visualizations stop drawing moving particle rows below
  the conventional `L/2` wave base when the seabed is deeper, because the
  remaining orbital motion is treated as practically negligible for engineering
  visualization.

A dotted `z = -L/2` wave-base line is shown for deep-water cases. Detailed
verification is documented in
[`docs/VALIDATION_CASES.md`](docs/VALIDATION_CASES.md).

## Physics Model and Important Assumptions

The current primary model is first-order finite-depth Airy wave theory for a
regular, monochromatic, progressive surface-gravity wave.

The simulator assumes an idealized fluid that is:

* incompressible;
* inviscid;
* irrotational;
* represented by a flat seabed;
* free from wave-current interaction;
* free from reflection, diffraction, and directional spreading.

The built-in diagnostics help identify conditions where finite-amplitude or
nonlinear effects may matter. These diagnostics are engineering screening tools,
not substitutes for project-specific standards, experiments, higher-order wave
theories, or validated numerical models.

## Key Corrections from the Original MATLAB Simulator

The Python implementation intentionally corrects several limitations identified
in the original MATLAB version:

* particle phase now depends on `kx - omega*t` at each horizontal location;
* particle motion is evaluated analytically rather than by stepping through
  geometrically sampled ellipse points;
* the plot uses the actual finite-depth wavelength rather than the deep-water
  wavelength as the default horizontal domain;
* the vertical coordinate uses mean sea level at `z = 0` and the seabed at
  `z = -d`;
* physical units are corrected and clarified;
* the historical deep-water total-energy display bug is removed;
* the old questionable first-order "mass transport velocity" expression is not
  reused as-is;
* numerically stable hyperbolic transfer functions are used for deep-water
  conditions;
* invalid physical inputs and theory-applicability concerns are reported.

See
[`MATLAB_TRANSLATION_NOTES.md`](MATLAB_TRANSLATION_NOTES.md)
for the translation history and detailed mapping.

## Development and Test

Run the Python unit tests:

```powershell
uv run pytest
```

Run the browser-physics parity tests when Node.js is available:

```powershell
node --test tests/web_physics.test.mjs
```

The current validation suite contains 19 passing Python tests and 5 passing
browser-physics parity tests. It includes representative shallow, intermediate,
and deep-water cases grounded in USACE engineering references or analytical
limiting solutions. See
[`docs/VALIDATION_CASES.md`](docs/VALIDATION_CASES.md).

Run linting:

```powershell
uv run ruff check .
```

Run static type checking:

```powershell
uv run mypy
```

The production code follows the project standards documented in
[`CODE_STANDARDS.md`](CODE_STANDARDS.md), including:

* typed function signatures;
* physically meaningful variable names;
* structured docstrings;
* modular responsibilities;
* production functions and methods kept within 50 source lines;
* Python lines kept within 79 characters.

## Current V1.0 Scope

V1.0 is intended to be a reliable and understandable foundation for regular
linear-wave calculations and visualization. It is not presented as a complete
commercial coastal or offshore hydrodynamics solver.

The following capabilities are not yet implemented:

* automatic wave-theory selection;
* Stokes II, III, or V wave theory;
* stream-function theory;
* cnoidal or solitary waves;
* irregular wave spectra;
* JONSWAP or Pierson-Moskowitz sea states;
* directional spreading;
* wave-current interaction;
* variable bathymetry and spatial shoaling evolution;
* refraction, diffraction, or reflection;
* standing waves;
* Morison-equation or other hydrodynamic force modules;
* structural response analysis.

## Roadmap

### V1.1 - Regular-wave field intelligence

Planned direction:

* interactive probe placement;
* time-history plots at selected points;
* velocity, acceleration, and pressure contours;
* vector fields;
* field extrema and envelopes;
* CSV export of calculated field values;
* reproducible scenario save/load.

### V2.0 - Multiple wave theories

Planned direction:

* theory-selection diagnostics;
* nonlinear regular-wave models;
* comparison of Airy and higher-order predictions.

### Later versions

Potential future expansion:

* irregular wave spectra;
* multi-component sea states;
* wave transformation;
* hydrodynamic loading without requiring structural response analysis;
* engineering study automation and batch comparison dashboards.

## Academic Origin and Acknowledgements

The foundation of this project grew from the author's postgraduate learning at
the Indian Institute of Technology Madras (IIT Madras).

The author gratefully acknowledges:

* **Prof. S. Nallayarasu**, whose guidance and teaching contributed to the
  author's development in ocean and offshore engineering;
* **Prof. V. Sundar**, whose coursework in wave hydrodynamics and ocean-wave
  mechanics provided key theoretical foundations that inspired the original
  MATLAB implementation.

The first MATLAB wave-parameter calculator and GUI simulator was independently
created by **Sambit Supriya Dash** as an academic software demonstration based
on concepts learned through coursework, lectures, and engineering study at IIT
Madras. The present Python repository is an independent modernization and is not
an official IIT Madras, faculty, laboratory, or publisher software product.

See [`ACKNOWLEDGEMENTS.md`](ACKNOWLEDGEMENTS.md) for the fuller project-origin
and acknowledgement statement.

The original MATLAB source files are retained under
`legacy_matlab_reference/` for educational traceability.

### Theory-map source lineage

The wave-theory applicability visualization cites the framework attributed to
Le Méhauté (1976) and the reproduction encountered through Prof. V. Sundar's
wave-mechanics material. The repository uses its own programmatic vector
reconstruction rather than embedding the scanned textbook figure. See
[`docs/THEORY_MAP_METHOD.md`](docs/THEORY_MAP_METHOD.md).

## Maintainer

* Sambit Supriya Dash

## Notes

* Do not use the simulator as the sole basis for safety-critical or
  certification decisions.
* Validate model assumptions before applying results to engineering design.
* Keep generated outputs and local virtual environments out of source control.
* Update this README whenever installation steps, outputs, physics assumptions,
  or supported capabilities change.
* Select and add an explicit open-source license before encouraging unrestricted
  external reuse or contributions.

[theory-map]: docs/assets/wave_theory_validity_map.svg
[gui-preview]: docs/assets/gui_preview.png
[demo-gif]: docs/assets/demo.gif

## License

This project is licensed under the MIT License. See the
[`LICENSE`](LICENSE) file for details.