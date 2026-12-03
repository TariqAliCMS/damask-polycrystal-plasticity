# Polycrystal Crystal Plasticity with DAMASK

![software](https://img.shields.io/badge/simulations-DAMASK%202.0.3-blue)
![model](https://img.shields.io/badge/model-phenomenological%20power%20law-orange)
![converged](https://img.shields.io/badge/resolution-converged%20(0.04%20%25)-success)

Full-field crystal-plasticity simulations of a 20-grain FCC polycrystal under **compression,
tension and shear**, run with the spectral solver of
[DAMASK](https://damask-multiphysics.org) (Düsseldorf Advanced Material Simulation Kit).
This repository contains the simulation setups, run and post-processing scripts, results and
figures. DAMASK itself is not included; see [Software](#software).

<p align="center">
  <img src="docs/figures/fig2_stress_and_slip_maps.png" width="100%"><br>
  <em>Von Mises stress (top) and accumulated slip (bottom) at 5 % strain, mid-plane slice of
  the 64 × 64 × 32 grid. The load axis is z (out of the page) for compression and tension.</em>
</p>

## Results at a glance

| Load case (5 % strain) | von Mises stress, 64 × 64 × 32 | 128 × 128 × 64 | difference |
|---|---|---|---|
| Compression | 83.60 MPa | 83.60 MPa | < 0.01 % |
| Tension | 82.67 MPa | 82.67 MPa | < 0.01 % |
| Shear | 84.19 MPa | 84.16 MPa | 0.04 % |

<p align="center"><img src="docs/figures/fig1_stress_strain.png" width="100%"></p>

- **Resolution-converged.** Doubling the resolution in every direction (8× the voxels)
  changes the response by less than 0.04 %.
- **Elastic–plastic transition.** Yielding sets in at about 77 MPa in tension and compression
  and about 80 MPa in shear, after which the power-law hardening takes over.
- **Tension and compression differ slightly** (82.67 vs 83.60 MPa at 5 %). This is a
  large-deformation effect captured by DAMASK's finite-strain formulation. A small-strain
  model would give the same value for both.
- **Stress and slip localise at grain boundaries and triple junctions,** and the stress level
  varies from grain to grain with crystal orientation.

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

## Reproduce

Requires DAMASK 2.0.3 (spectral solver, built with PETSc) and Python 3 with numpy, matplotlib
and h5py.

```bash
export DAMASK_SPECTRAL=/path/to/damask-2.0.3/bin/DAMASK_spectral
export DAMASK_ROOT=/path/to/damask-2.0.3
export DAMASK_NUM_THREADS=4

scripts/run_case.sh 64x64x32 compression        # also: tension, shear; 128x128x64
scripts/postprocess.sh runs/64x64x32_compression
```

`postprocess.sh` uses DAMASK's `postResults` and needs a Python whose numpy and h5py builds
match; pass one with `PYTHON=/path/to/python3` if the default does not import h5py.

The tables and figures in this repository were made with

```bash
pip install -r requirements.txt
python scripts/analysis.py <directory with poly20_<grid>/<case>/postProc> .
```

## Files

| File | Contents |
|---|---|
| `inputs/polycrystal_20grains_64x64x32.geom`, `..._128x128x64.geom` | grain maps |
| `inputs/material.config` | phase, plasticity and hardening parameters, grain orientations |
| `inputs/compression.load`, `tension.load`, `shear.load` | load cases |
| `scripts/run_case.sh` | runs one case with DAMASK |
| `scripts/postprocess.sh` | extracts averaged and full-field tables with `postResults` |
| `scripts/analysis.py` | Cauchy and von Mises stress, tables and figures |
| `results/stress_strain_<case>_<grid>.csv` | deformation gradient, Cauchy stress and von Mises stress per increment |

## Software

Simulations were run with DAMASK 2.0.3 by the Max-Planck-Institut für Eisenforschung,
Düsseldorf. DAMASK is open-source software, available at https://damask-multiphysics.org.
Reference: F. Roters et al., *DAMASK – The Düsseldorf Advanced Material Simulation Kit for
modeling multi-physics crystal plasticity, thermal, and damage phenomena from the single
crystal up to the component scale*, Computational Materials Science **158**, 420–478 (2019).

## Author

Tariq Ali, Computational Materials Science Lab, School of Materials Science and Engineering,
Kookmin University, Seoul.
