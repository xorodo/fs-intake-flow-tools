# fs-intake-flow-tools

Lightweight Python engineering utilities for **Formula Student / FSAE** intake system preliminary design and 1D compressible flow calculations.

## Overview

Formula Student internal combustion rules require all intake air to pass through a single circular restrictor (typically **20 mm** for gasoline or **19 mm** for E85, depending on class regulations). Because choked flow at the restrictor throat sets the upper bound on engine mass flow and power, accurate early-stage sizing of the restrictor, runners, and plenum is essential before running full 1D (GT-POWER / Ricardo WAVE) or 3D CFD simulations.

This repository provides zero-dependency Python 3 scripts for quick parameter sweeps and design sanity checks.

## Included Tools

### 1. `restrictor_flow.py` — Restrictor Choked Flow Calculator
Calculates 1D isentropic choked (Mach 1) mass flow rate through circular restrictors, accounting for:
- Throat diameter (defaults to comparing **20 mm** and **19 mm** restrictors)
- Venturi discharge coefficient ($C_d$)
- Ambient air temperature and track elevation (ISA pressure model)
- Theoretical maximum power estimate from target AFR and BSFC

**Example usage:**
```bash
python3 restrictor_flow.py --diameters 20 19 --cd 0.96 --temp-c 25 --altitude-m 0
```

### 2. `runner_plenum_sizing.py` — Runner & Plenum Preliminary Sizing
Provides first-order intake geometry calculations:
- Reflective pressure wave runner lengths for 2nd, 3rd, and 4th harmonics
- Mean intake runner gas velocity and Mach number check (to avoid local choking)
- Helmholtz resonator frequency of the runner–plenum system
- Plenum-to-displacement volume ratio check

**Example usage:**
```bash
python3 runner_plenum_sizing.py --disp-cc 599 --cylinders 4 --rpm 9500 --runner-id 32 --plenum-l 2.4
```

## Requirements

- Python 3.9+ (uses only the Python standard library; no external packages required).

## License

MIT License — see `LICENSE` for details.
