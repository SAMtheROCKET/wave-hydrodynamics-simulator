# Wave-Theory Applicability Map Reconstruction Method

## Purpose

The repository does **not** redistribute the scanned textbook figure used during
initial development. Instead, the GUI and documentation use an original,
programmatically generated vector map.

The implementation is inspired by the wave-theory applicability diagram
attributed to Bernard Le Méhauté (1976) and reproduced as Fig. 5.2 in the
finite-amplitude wave-theory chapter of V. Sundar's *Ocean Wave Mechanics:
Applications in Marine Structures*.

## Source lineage

Primary conceptual source:

> Le Méhauté, B. (1976). *An Introduction to Hydrodynamics and Water Waves*.
> Springer-Verlag, New York. DOI: `10.1007/978-3-642-85567-2`.

Reference reproduction consulted during reconstruction:

> Sundar, V. (2016). *Ocean Wave Mechanics: Applications in Marine
> Structures*. John Wiley & Sons / Athena Academic. Chapter 5, "Finite
> Amplitude Wave Theories," Fig. 5.2.
> DOI: `10.1002/9781119241652`.

The vector chart in this repository is **not a facsimile** of either published
figure. Typography, layout, colors, fills, labels, and rendering are original.

## Dimensionless axes

The chart uses:

\[
X = \frac{d}{gT^2}
\]

and:

\[
Y = \frac{H}{gT^2}
\]

where `d` is water depth, `H` is wave height, `T` is wave period, and `g` is
gravity.

## Equation-derived boundaries

### Shallow- and deep-water regime markers

The conventional limits are:

\[
\frac{d}{L} = \frac{1}{20}
\]

and:

\[
\frac{d}{L} = \frac{1}{2}
\]

The map converts those limits into `d/(gT^2)` using the linear dispersion
identity:

\[
\mu\tanh\mu = 4\pi^2\frac{d}{gT^2},
\qquad
\mu = kd = 2\pi\frac{d}{L}.
\]

### Ursell-style boundary

The labelled source criterion:

\[
\frac{HL^2}{d^3} = 26
\]

is evaluated by solving the nondimensional linear dispersion relation for
`kd`, then transforming the criterion into `H/(gT^2)`.

### Breaking-limit reconstruction

The source map labels the shallow-water limit:

\[
\frac{H}{d} = 0.78
\]

and the deep-water steepness limit:

\[
\frac{H_0}{L_0} = 0.14.
\]

The repository uses an original smooth asymptotic blend between those two
limits. This preserves the labelled shallow- and deep-water behavior while
avoiding a copied raster curve. It is a reconstruction, not an assertion that
the source used the same blending equation.

### Quarter-breaking-height boundary

The labelled relation:

\[
H = \frac{H_b}{4}
\]

is calculated from the reconstructed breaking envelope.

## Independently digitized boundaries

Two theory-order separation curves without a complete analytical definition in
the consulted figure are represented by a small set of independently read
log-log coordinates:

- the upper boundary of the linear/Airy region;
- the upper boundary of the Stokes third-order region.

The stored points are interpolated in logarithmic coordinates. They are kept
explicitly in `src/wave_hydrodynamics/theory_map.py` so their provenance is
visible and reviewable.

These digitized curves should be treated as approximate educational guidance.
They can be replaced later by verified analytical criteria or higher-quality
reference data without changing the GUI architecture.

## Stream-function region

The map shows stream-function theory as an **overlapping applicability band**
rather than as a mutually exclusive solver region. This reflects the fact that
theory-validity diagrams often communicate overlapping practical choices, not
one universally mandatory solver for every point.

## Current V1.0 solver behavior

The highlighted point does **not** select the numerical solver in V1.0.
Regardless of the mapped region, V1.0 continues to calculate the wave field
with first-order Airy / linear wave theory.

The GUI therefore reports both:

- **Current V1.0 solver**; and
- **Map position / approximate applicability region**.

Automatic theory selection is reserved for a later release in which the
corresponding nonlinear solvers are actually implemented and validated.
