# Polycrystal Crystal Plasticity: DAMASK and my GPU Solver (cpfft)

![software](https://img.shields.io/badge/simulations-DAMASK%202.0.3-blue)
![model](https://img.shields.io/badge/model-phenomenological%20power%20law-orange)
![converged](https://img.shields.io/badge/resolution-converged%20(0.04%20%25)-success)
![cpfft](https://img.shields.io/badge/cpfft%20vs%20DAMASK-within%200.7%20%25-success)

Full-field crystal-plasticity simulations of a 20-grain FCC polycrystal under **compression,
tension and shear**, run with the spectral solver of
[DAMASK](https://damask-multiphysics.org) (Düsseldorf Advanced Material Simulation Kit).
The same 20-grain problem was also solved with **cpfft**, my own GPU (CUDA) FFT
crystal-plasticity solver, and compared with DAMASK; see
[cpfft compared with DAMASK](#cpfft-compared-with-damask).
This repository contains results, figures and data only. DAMASK itself is not included;
see [Software](#software).

## 3D results (128 × 128 × 64, 20 grains, 5 % strain)

### Von Mises stress

| Compression | Tension | Shear |
|:---:|:---:|:---:|
| <img src="docs/3d/compression/damask_c_3d_stress_movie.gif" width="100%"> | <img src="docs/3d/tension/damask_t_3d_stress_movie.gif" width="100%"> | <img src="docs/3d/shear/damask_s_3d_stress_movie.gif" width="100%"> |

### Equivalent strain

| Compression | Tension | Shear |
|:---:|:---:|:---:|
| <img src="docs/3d/compression/damask_c_3d_strain_movie.gif" width="100%"> | <img src="docs/3d/tension/damask_t_3d_strain_movie.gif" width="100%"> | <img src="docs/3d/shear/damask_s_3d_strain_movie.gif" width="100%"> |

### Grain deformation

| Compression | Tension | Shear |
|:---:|:---:|:---:|
| <img src="docs/3d/compression/damask_c_3d_grain_movie.gif" width="100%"> | <img src="docs/3d/tension/damask_t_3d_grain_movie.gif" width="100%"> | <img src="docs/3d/shear/damask_s_3d_grain_movie.gif" width="100%"> |

Each animation runs over the 30 load increments to 5 % strain. Displacements are amplified
×2 so that the deformation is visible. The stress and strain views are drawn on an averaged
deformed shape and coloured with the DAMASK fields; the grain view uses the DAMASK deformed
shape. Full-resolution stills at increments 1, 10, 20 and 30 are in [`docs/3d/`](docs/3d).

- **Stress concentrates at grain boundaries and triple junctions,** and its level changes from
  grain to grain with crystal orientation (about 60–115 MPa, against a mean of about 83 MPa).
- **Strain is heterogeneous too:** the most strained regions carry about 1.6 times the average
  strain, and hard-oriented grains deform noticeably less.
- **Compression and tension produce very similar patterns;** shear activates a different set of grains.

## Stress–strain response

<p align="center"><img src="docs/figures/damask_stress_strain.png" width="70%"></p>

| Load case (5 % strain) | von Mises stress, 64 × 64 × 32 | 128 × 128 × 64 | difference |
|---|---|---|---|
| Compression | 83.60 MPa | 83.60 MPa | < 0.01 % |
| Tension | 82.67 MPa | 82.67 MPa | < 0.01 % |
| Shear | 84.19 MPa | 84.16 MPa | 0.04 % |

- **Resolution-converged.** Doubling the resolution in every direction (8× the voxels)
  changes the response by less than 0.04 %.
- **Elastic–plastic transition.** Yielding sets in at about 77 MPa in tension and compression
  and about 80 MPa in shear, after which the power-law hardening takes over.
- **Tension and compression differ slightly** (82.67 vs 83.60 MPa at 5 %), a large-deformation
  effect captured by DAMASK's finite-strain formulation.

## cpfft compared with DAMASK

cpfft is a full-field crystal-plasticity solver that I wrote in CUDA. It runs entirely on
one GPU in double precision. It uses the same spectral (FFT) approach as DAMASK but a
small-strain formulation. Both codes were given the same grains, orientations, material
constants and loading (128 × 128 × 64 voxels, 30 load steps to 5 %).

<p align="center"><img src="docs/cpfft/cpfft_vs_damask_tension.png" width="70%"></p>

**Figure 1.** Tension: von Mises stress against applied strain. Line: DAMASK. Circles: cpfft.

<p align="center"><img src="docs/cpfft/cpfft_vs_damask_compression.png" width="70%"></p>

**Figure 2.** Compression. The two codes agree to 0.7 % at 5 % strain.

<p align="center"><img src="docs/cpfft/cpfft_vs_damask_shear.png" width="70%"></p>

**Figure 3.** Shear. The two codes agree to 0.04 %.

| Load case (5 % strain) | DAMASK | cpfft | difference |
|---|---|---|---|
| Tension | 82.67 MPa | 83.02 MPa | +0.43 % |
| Compression | 83.60 MPa | 83.02 MPa | −0.69 % |
| Shear | 84.16 MPa | 84.20 MPa | +0.04 % |

- **The two codes agree within 0.7 % over the whole curve** in all three load cases.
- **The small remaining difference is the strain measure.** cpfft is small-strain, so it gives
  exactly the same stress in tension and compression. DAMASK is finite-strain and gives slightly
  different values (82.67 vs 83.60 MPa); cpfft sits between them.

### 3D fields at 5 % strain

The same 20 grains, shown on the surfaces of the 128 × 128 × 64 box at the last load step.
Left: cpfft. Right: DAMASK. Both use the same colour scale.

<p align="center"><img src="docs/cpfft/fields/tension_3d_stress.png" width="100%"></p>

**Figure 4.** Tension, von Mises stress. It ranges from about 60 to 115 MPa and changes mainly
from grain to grain. cpfft and DAMASK give the same pattern in every grain.

<p align="center"><img src="docs/cpfft/fields/tension_3d_strain.png" width="100%"></p>

**Figure 5.** Tension, equivalent strain. The local strain ranges from about 3 % to 9 % for an
applied 5 %; the highest strains form narrow bands that start at grain boundaries.

<p align="center"><img src="docs/cpfft/fields/tension_3d_grain.png" width="100%"></p>

**Figure 6.** Tension, the grains on the deformed box.

<p align="center"><img src="docs/cpfft/fields/compression_3d_stress.png" width="100%"></p>

**Figure 7.** Compression, von Mises stress.

<p align="center"><img src="docs/cpfft/fields/compression_3d_strain.png" width="100%"></p>

**Figure 8.** Compression, equivalent strain.

<p align="center"><img src="docs/cpfft/fields/shear_3d_stress.png" width="100%"></p>

**Figure 9.** Shear, von Mises stress.

<p align="center"><img src="docs/cpfft/fields/shear_3d_strain.png" width="100%"></p>

**Figure 10.** Shear, equivalent strain.

The grain views for compression and shear are in [`docs/cpfft/fields/`](docs/cpfft/fields).

### Along a line through the grains

Every component along a line of 128 voxels that crosses several grains, at 5 % tension.
Black dashed: cpfft. Red solid: DAMASK.

<p align="center"><img src="docs/cpfft/fields/tension_line_stress_profile.png" width="100%"></p>

**Figure 11.** The six stress components. The axial stress σ₃₃ stays between about 50 and
120 MPa; the other components change sign at grain boundaries. The two codes follow the same
profile, with differences of a few MPa inside some grains.

<p align="center"><img src="docs/cpfft/fields/tension_line_rss_profile.png" width="100%"></p>

**Figure 12.** Resolved shear stress on all twelve {111}⟨110⟩ slip systems. The two codes agree
on every system.

<p align="center"><img src="docs/cpfft/fields/tension_line_crss_profile.png" width="100%"></p>

**Figure 13.** Slip resistance (CRSS) on all twelve slip systems, about 32–35 MPa. The two codes
agree on every system.

The strain profiles, and all profiles for compression and shear, are in
[`docs/cpfft/fields/`](docs/cpfft/fields).

### Lattice rotation and texture

cpfft also tracks the rotation of the crystal lattice in every voxel. These figures compare
it with DAMASK on the 64 × 64 × 32 grid at 5 % strain.

<p align="center"><img src="docs/cpfft/cpfft_texture_rotation_distribution.png" width="85%"></p>

**Figure 14.** How far the lattice has rotated in each voxel after 5 % strain, for the three
load cases. The cpfft and DAMASK histograms lie on top of each other.

<p align="center"><img src="docs/cpfft/cpfft_texture_pf_tension.png" width="85%"></p>

**Figure 15.** {111} pole figures in tension. Left: the 20 initial orientations. Each grain
spreads into a small cluster as it deforms, and cpfft (middle) and DAMASK (right) give the
same clusters.

Data: [`results/cpfft_vs_damask_128x128x64.csv`](results/cpfft_vs_damask_128x128x64.csv).

## Simulation setup

| | |
|---|---|
| Microstructure | 20 grains, each with its own orientation, box 1 × 1 × 0.5 |
| Grids | 64 × 64 × 32 (131 072 voxels) and 128 × 128 × 64 (1 048 576 voxels), same grains |
| Crystal structure | FCC, 12 {111}⟨110⟩ slip systems |
| Elasticity | cubic, C₁₁ = 295.25 GPa, C₁₂ = 122.93 GPa, C₄₄ = 86.16 GPa (elastically isotropic) |
| Plasticity | phenomenological power law: γ̇₀ = 10⁻³ s⁻¹, n = 5 |
| Hardening | τ₀ = 31 MPa, τ_sat = 63 MPa, h₀ = 75 MPa, a = 2.25; latent hardening 1 / 1 / 1.4 |
| Compression / tension | Ḟ₃₃ = ∓10⁻³ s⁻¹, lateral stresses zero, 50 s in 30 increments (5 % strain) |
| Shear | symmetric shear Ḟ₁₃ = Ḟ₃₁ = 10⁻³ s⁻¹, 25 s in 30 increments (5 % engineering shear strain) |

## Code

The source code is not publicly available. This repository contains the results, figures and data only. Access to the code can be requested from the author.

## Software

Simulations were run with DAMASK 2.0.3 by the Max-Planck-Institut für Eisenforschung,
Düsseldorf. DAMASK is open-source software, available at https://damask-multiphysics.org.
Reference: F. Roters et al., *DAMASK – The Düsseldorf Advanced Material Simulation Kit for
modeling multi-physics crystal plasticity, thermal, and damage phenomena from the single
crystal up to the component scale*, Computational Materials Science **158**, 420–478 (2019).

## Author

Tariq Ali, School of Materials Science and Engineering,
Kookmin University, Seoul.
