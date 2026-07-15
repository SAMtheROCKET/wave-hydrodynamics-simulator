# Validation Cases

This document records the source-grounded and analytical validation cases used
for Wave Hydrodynamics Simulator V1.0.

The objective is not merely to test that the code repeats its own calculations.
The tests compare the solver with published engineering reference values or
independently evaluated limiting solutions of the same governing equations.

## Governing reference framework

The V1.0 solver uses the linear finite-depth dispersion relation:

\[
\omega^2 = gk\tanh(kd)
\]

with:

\[
L = \frac{2\pi}{k},
\qquad
C = \frac{L}{T}.
\]

The conventional water-depth classifications are:

* shallow water: \(d/L < 1/20\);
* intermediate water: \(1/20 \le d/L \le 1/2\);
* deep water: \(d/L > 1/2\).

The U.S. Army Corps of Engineers Coastal Engineering Manual is used as an
external engineering reference for the dispersion relation and representative
published values.

## Case 1 - Deep-water analytical reference

### Inputs

```text
Water depth = 100.0 m
Wave height = 1.8 m
Wave period = 6.0 s
Gravity     = 9.81 m/s^2
```

The depth is intentionally chosen to be much larger than one-half of the
resulting wavelength so that the finite-depth solution approaches the
Deep-water limit.

### Source-equation reference

The USACE Coastal Engineering Manual linear-wave framework uses the standard
deep-water wavelength relation:

\[
L_0 = \frac{gT^2}{2\pi}.
\]

For `T = 6 s` and `g = 9.81 m/s^2`:

```text
L0 = 56.2071597023 m
```

### High-precision independent evaluation

```text
Finite-depth wavelength = 56.2071596804 m
Deep-water wavelength   = 56.2071597023 m
Relative depth d/L      = 1.7791327754
Group factor n          = 0.5000000044
```

### Automated assertions

The test verifies:

* classification as `DEEP WATER`;
* finite-depth wavelength converging to the analytical deep-water value;
* group-velocity factor approaching the deep-water limit of 0.5.

## Case 2 - Intermediate-water published reference

### Inputs

```text
Water depth = 2.5 m
Wave height = 1.0 m
Wave period = 10.0 s
Gravity     = 9.81 m/s^2
```

### Published reference

USACE Engineer Manual EM 1110-2-1614 includes an example using a 10-second wave
at a water depth of 2.5 m and reports a linear-theory wavelength of:

```text
L = 48.7 m
```

The automated test uses `H = 1.0 m` because, within first-order linear wave
theory, the dispersion-derived wavelength depends on period and depth rather
than wave height.

### High-precision independent evaluation

```text
Finite-depth wavelength = 48.6910499713 m
Relative depth d/L      = 0.0513441382
Phase celerity           = 4.8691049971 m/s
Group factor n           = 0.9669226739
```

The relative depth is just above the conventional shallow-water threshold,
placing the case in `INTERMEDIATE WATER`.

### Automated assertions

The test verifies:

* classification as `INTERMEDIATE WATER`;
* wavelength within 0.02 m of the published 48.7 m value.

## Case 3 - Shallow-water analytical limit

### Inputs

```text
Water depth = 1.0 m
Wave height = 0.2 m
Wave period = 20.0 s
Gravity     = 9.81 m/s^2
```

For shallow water, the linear dispersion relation approaches:

\[
C \approx \sqrt{gd}.
\]

The independently evaluated shallow-water limit is:

```text
sqrt(g*d) = 3.1320919527 m/s
```

The full finite-depth solver gives:

```text
Finite-depth wavelength = 62.5367841748 m
Relative depth d/L      = 0.0159905888
Phase celerity           = 3.1268392087 m/s
Group factor n           = 0.9966509210
```

### Automated assertions

The test verifies:

* classification as `SHALLOW WATER`;
* phase celerity within 0.3 percent of \(\sqrt{gd}\);
* group-velocity factor approaching the shallow-water limit of 1.0.

## Case 4 - Historical IIT Madras MATLAB example

### Inputs

```text
Water depth = 12.0 m
Wave height = 3.0 m
Wave period = 6.0 s
```

### Independently evaluated values

```text
Finite-depth wavelength = 50.7334931560 m
Relative depth d/L      = 0.2365301353
Phase celerity           = 8.4555821927 m/s
Group celerity           = 5.5175681039 m/s
```

The existing regression tests verify these values and idealized local to
deep-water energy-flux conservation.

## Deep-water wave-base verification

The common engineering statement that wave-induced orbital motion becomes
negligible below a depth of approximately one-half wavelength is an
approximation, not an exact mathematical cutoff.

For deep-water Airy theory, orbital amplitude decays approximately as:

\[
\exp(kz).
\]

At:

\[
z = -L/2,
\]

this gives approximately:

\[
\exp(-\pi) \approx 0.0432,
\]

or about 4.3 percent of the surface amplitude.

V1.0 therefore follows two separate rules:

1. the analytical Airy solver remains continuous and does not force particle
   motion to zero at \(L/2\);
2. the desktop and browser visualizations stop drawing moving particle rows
   below the conventional \(L/2\) wave base when the seabed is deeper, because
   the remaining motion is treated as practically negligible for visualization.

This avoids presenting a false mathematical discontinuity while preserving the
standard engineering interpretation of the deep-water wave base.

## Reference sources

1. U.S. Army Corps of Engineers, *Coastal Engineering Manual*,
   EM 1110-2-1100, Part II, Water Wave Mechanics, including the linear
   dispersion framework and deep- and shallow-water limiting relations.
2. U.S. Army Corps of Engineers, *Design of Coastal Revetments, Seawalls, and
   Bulkheads*, EM 1110-2-1614, 30 June 1995, example reporting `L = 48.7 m`
   for `d = 2.5 m` and `T = 10 s`.
3. The historical MATLAB case retained in this repository and independently
   re-evaluated from the finite-depth dispersion relation.

The external reference values are intentionally few and transparent. Future
versions should add more benchmark cases whenever new wave theories or physical
processes are implemented.
