# Physics Notes

## Coordinate and Wave Convention

The package uses the standard still-water coordinate system:

```text
Mean sea level: z = 0
Seabed:         z = -d
Wave travel:    positive x direction
Wave phase:     theta = k*x - omega*t
```

The first-order free surface is:

```text
eta(x, t) = a*cos(k*x - omega*t)
```

where `a = H/2`.

## Finite-Depth Dispersion

The numerical solver finds the positive wave number `k` satisfying:

```text
omega^2 = g*k*tanh(k*d)
```

The wavelength is then:

```text
L = 2*pi/k
```

This replaces the symbolic MATLAB wavelength solve.

## Phase and Group Celerity

```text
C  = L/T
n  = 0.5 * [1 + 2*k*d/sinh(2*k*d)]
Cg = n*C
```

The code evaluates the group-velocity factor with its deep-water asymptotic
limit when the direct hyperbolic expression would overflow.

## Mean Wave Energy and Energy Flux

For linear regular waves:

```text
PE = rho*g*a^2/4
KE = rho*g*a^2/4
E  = PE + KE = rho*g*H^2/8
P  = E*Cg
```

The package reports energy density as `J/m^2` and energy flux per unit crest
width as `W/m`.

## Shoaling Transformation

The equivalent deep-water height is obtained by idealized energy-flux
conservation:

```text
Ks = sqrt(C0 / (2*Cg))
H0 = H / Ks
```

This assumes no dissipation, reflection, current interaction, refraction, or
breaking between the compared states.

## Particle Orbit Geometry

At a mean particle elevation `z`, the Airy-wave orbit semi-axes are:

```text
D(z) = a*cosh[k*(d+z)] / sinh(k*d)
B(z) = a*sinh[k*(d+z)] / sinh(k*d)
```

The code evaluates these ratios with exponentially scaled formulas to avoid
`inf/inf` overflow in very deep water.

## Corrected Particle Motion

Instead of advancing particles through a geometrically sampled ellipse by
array index, each particle is evaluated directly from its own local phase:

```text
xi   = -D*sin(theta)
zeta =  B*cos(theta)
```

This means particles at different horizontal locations no longer move with an
incorrect shared phase.

## Deep-Water Wave Base and Particle-Motion Decay

For deep-water Airy waves, orbital motion decays approximately exponentially
with depth. The conventional engineering wave base is often taken as:

\[
z_b = -rac{L}{2}.
\]

This is not a mathematical cutoff. In the deep-water limit, the orbital
amplitude ratio at this depth is approximately:

\[
e^{-\pi} pprox 0.0432.
\]

Therefore about 4.3 percent of the surface orbital amplitude remains at
`z = -L/2`. The exact finite-depth Airy equations remain continuous below this
depth.

V1.0 uses the following explicit convention:

* physics functions retain the exact Airy solution throughout the valid water
  column;
* visualizations stop drawing moving particle rows below `L/2` when the seabed
  lies deeper than the conventional wave base;
* a dotted `z = -L/2` reference line is shown for deep-water cases.

This keeps the numerical model physically continuous while matching the common
engineering interpretation that motion below the wave base is practically
negligible.

## Particle Velocity and Acceleration

The corresponding first-order velocities are:

```text
u = omega*D*cos(theta)
w = omega*B*sin(theta)
```

and the local accelerations are:

```text
du/dt =  omega^2*D*sin(theta)
dw/dt = -omega^2*B*cos(theta)
```

## Dynamic Pressure

The first-order dynamic pressure fluctuation is calculated separately from
hydrostatic pressure:

```text
p_dynamic = rho*g*a
            * cosh[k*(d+z)] / cosh(k*d)
            * cos(theta)
```

## Stokes Drift

The old MATLAB quantity labelled mass-transport velocity was not retained
because its amplitude dependence was inconsistent with a second-order mean
drift quantity. The Python package instead provides the finite-depth
second-order Stokes-drift diagnostic:

```text
U_stokes(z) = omega*k*a^2
              * cosh[2*k*(d+z)]
              / [2*sinh(k*d)^2]
```

It is intentionally exposed as a separate second-order diagnostic while the
main instantaneous wave field remains first-order Airy theory.

## Theory-Screening Diagnostics

The package reports:

- relative depth `d/L`
- wave steepness `H/L`
- relative wave height `H/d`
- Ursell number `H*L^2/d^3`
- Miche-type breaking screening
- depth-limited breaking screening

These are engineering diagnostics, not automatic proof that a theory is valid.
The thresholds used by the software should be reviewed for the intended
research, laboratory, offshore, or design-code context before engineering use.

## Material Free-Surface Visualization

The GUI draws the free surface using the same first-order displacement field
that is applied to reference particles placed at `z = 0`.

For a mean surface coordinate `x0`:

```text
x_surface = x0 + xi(x0, 0, t)
z_surface = zeta(x0, 0, t)
```

This Lagrangian visualization keeps the top reference particles attached to the
plotted material surface. It is used for visual consistency in the animation;
the underlying first-order Airy model assumptions are unchanged.

## Wave-Theory Applicability Map

The optional GUI theory map calculates:

```text
X = d / (g*T^2)
Y = H / (g*T^2)
```

and places the current user case directly in those physical logarithmic
coordinates. No source-image pixel calibration is used.

The repository now renders its own original vector map. The implementation is
inspired by the wave-theory applicability diagram attributed to Le Méhauté
(1976), as reproduced in V. Sundar's *Ocean Wave Mechanics: Applications in
Marine Structures*, Chapter 5, Fig. 5.2.

The reconstruction combines:

- equation-derived shallow- and deep-water regime boundaries;
- the labelled `H*L^2/d^3 = 26` criterion;
- the labelled `H/d = 0.78` shallow breaking limit;
- the labelled `H0/L0 = 0.14` deep-water steepness limit;
- the labelled `H = Hb/4` relation;
- independently digitized log-log points for two remaining theory-order
  separation curves.

The breaking envelope is an original smooth asymptotic reconstruction between
the labelled shallow- and deep-water limits. It is not claimed to reproduce
the exact curve-generation method used in the historical source.

The map is an interpretation and communication aid. V1.0 **always continues
to solve the wave field with Airy / linear wave theory**, even when the map
places the input in a Stokes, cnoidal, or stream-function applicability
region. Automatic solver selection will only be introduced after the
corresponding nonlinear theories are implemented and validated.

See [`docs/THEORY_MAP_METHOD.md`](docs/THEORY_MAP_METHOD.md) for source
lineage, equations, digitization provenance, and reconstruction details.
