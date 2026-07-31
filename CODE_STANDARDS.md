# Code Standards Used in V1.0

## Naming

Non-constant variables carry an intuitive physical name followed by a type
suffix where practical:

```text
water_depth_float
wave_number_float
particle_state_obj
horizontal_coordinates_ndarray
report_lines_list
breaking_heights_tuple
no_animation_bool
output_path_path
```

Physical and numerical constants are uppercase and are defined in
`constants.py` after imports.

## Functions and Methods

Production functions and methods:

- have Python type annotations
- have a one-line action-oriented summary
- include `Brief`, `Args`, `Returns`, and `Warnings` docstring sections
- are limited to at most 50 source lines
- avoid one-letter physical variable names

The `main()` orchestration function is limited to 100 lines and is currently
40 source lines.

## Line Length

All Python source lines are limited to 79 characters.

## Separation of Responsibilities

- `constants.py`: physical and numerical defaults
- `models.py`: immutable typed domain models
- `validation.py`: input validation
- `dispersion.py`: finite-depth root solving
- `hyperbolic.py`: numerically stable transfer functions
- `properties.py`: bulk wave properties, energy, and shoaling
- `diagnostics.py`: theory and breaking screening
- `kinematics.py`: surface, orbit, velocity, acceleration, pressure, drift
  (frozen Airy implementation; theory-agnostic call sites go through
  `theories/` instead of importing this module directly)
- `grid.py`: simulation coordinates
- `theories/base.py`: the `WaveTheory` contract every theory must satisfy
- `theories/airy.py`: the frozen V1.0 Airy adapter (delegates only, no
  duplicated physics)
- `theories/registry.py`: theory lookup by name, used by every call site
  instead of importing a specific theory implementation
- `field_utils.py`: theory-generic visualization helpers (material
  free-surface coordinates, sampled orbit paths) shared by the CLI and GUI
- `visualization.py`: animation only
- `reporting.py`: human-readable output only
- `main.py`: thin application orchestration only

## Numerical Verification

The included tests check:

1. the original `d=12 m`, `H=3 m`, `T=6 s` example
2. local and equivalent deep-water energy-flux conservation
3. zero vertical orbital motion at the seabed
4. different spatial phases at separated particle columns
5. finite numerical results for an extreme deep-water hyperbolic case
