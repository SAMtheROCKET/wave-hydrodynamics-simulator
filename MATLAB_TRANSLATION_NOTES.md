# MATLAB-to-Python Translation Notes

## Original MATLAB Quantities

| MATLAB | Python | Meaning |
|---|---|---|
| `g` | `gravity_acceleration_float` | gravitational acceleration |
| `rho` | `water_density_float` | water density |
| `d` | `water_depth_float` | still-water depth |
| `H` | `wave_height_float` | wave height |
| `T` | `wave_period_float` | wave period |
| `Lo` | `deep_water_wavelength_float` | deep-water wavelength |
| `L` | `wavelength_float` | finite-depth wavelength |
| `sigma` | `angular_frequency_float` | angular frequency |
| `k` | `wave_number_float` | wave number |
| `C` | `phase_celerity_float` | local phase celerity |
| `Co` | `deep_water_celerity_float` | deep-water phase celerity |
| `n` | `group_velocity_factor_float` | `Cg/C` |
| `CG` | `group_celerity_float` | group celerity |
| `PE` | `potential_energy_density_float` | mean potential energy |
| `KE` | `kinetic_energy_density_float` | mean kinetic energy |
| `TE` | `total_energy_density_float` | total mean wave energy |
| `P` | `energy_flux_float` | wave power per crest width |
| `Ks` | `shoaling_coefficient_float` | shoaling coefficient |
| `Ho` | `deep_water_wave_height_float` | equivalent deep-water height |

## Main Physics Corrections

### 1. Dispersion

MATLAB solved wavelength symbolically. Python solves the positive wave number
from:

```text
g * k * tanh(k * d) - omega^2 = 0
```

using a bracketed numerical root solve.

### 2. Particle Phase

The old animation reused the same orbit-array index for all x locations. The
Python version evaluates each particle with its own:

```text
phase = k * x_reference - omega * time
```

### 3. Particle Time Parameterization

The old code sampled the ellipse geometrically in x. The Python version uses
analytical trigonometric expressions, giving physically uniform phase evolution.

### 4. Vertical Coordinates

The Python version uses the standard convention:

```text
MSL:     z = 0
Seabed:  z = -d
```

### 5. Restored Kinematics

The Python implementation exposes:

- horizontal velocity
- vertical velocity
- horizontal acceleration
- vertical acceleration
- dynamic pressure
- second-order Stokes drift

These are modular calculations rather than commented blocks inside one script.
