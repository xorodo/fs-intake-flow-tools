# fs-intake-flow-tools
[[https://github.com/xorodo/fs-intake-flow-tools/actions/workflows/tests.yml/badge.svg]](https://github.com/xorodo/fs-intake-flow-tools/actions/workflows/tests.yml)
Zero-dependency Python 3 engineering utilities for **Formula Student / FSAE** intake system sizing, 1D compressible restrictor flow analysis, fuel injector demand checks, and drivetrain/aero speed verification.

Calibrated with a real **Honda CBR600RR (599 cc, 4-cylinder)** Formula Student IC baseline (20 mm restrictor, 32 mm servo-controlled ETC, 2150 cc plenum, 200 mm runners, MoTeC M800 ECU, 3.23 final drive).

## Baseline Vehicle Parameters (`data/cbr600rr_baseline.json`)

| Subsystem | Parameter | Value |
| :--- | :--- | :--- |
| **Engine** | Model / Displacement | Honda CBR600RR (2016), 599 cc I4 (67 × 42.5 mm, CR 12.2:1) |
| **Output (Dyno)** | Peak Power / Peak Torque | 50 kW @ 10,000 rpm / 58 Nm @ 8,000 rpm |
| **Intake** | Restrictor / Throttle Body | 20 mm circular restrictor / 32 mm linear ETC (MoTeC M800) |
| **Plenum & Runners** | Volume / Runner Length | 2150 cc (3.59× disp.) / 200 mm (3D-printed rapid prototype) |
| **Fuel System** | Injectors / Rail Pressure | 4× Denso 12-hole (25 mm before valve) @ 3.45 bar |
| **Exhaust** | Header Configuration | 4-2-1, 650 mm effective length (33 mm primary / 53 mm collector) |
| **Drivetrain** | Final Drive / Tires | 3.23:1 (525 chain, Drexler LSD) / 20.5×7.0-13 Hoosier R25B |
| **Aero & Mass** | Mass (w/ driver) / Aero | 298 kg / Cl 2.6, Cd 1.38, A = 1.35 m² (DRS rear wing) |

## Repository Structure

```text
fs-intake-flow-tools/
├── data/
│   └── cbr600rr_baseline.json     # Vehicle & powertrain baseline specs
├── tests/
│   └── test_calculations.py       # Unit tests (Python unittest)
├── restrictor_flow.py             # 1D choked flow, choke RPM & dyno comparison
├── runner_plenum_sizing.py        # Wave tuning, Mach check & Helmholtz resonance
├── fuel_and_drivetrain_check.py   # Injector sizing & 6-speed aero drag margin
├── LICENSE                        # MIT License
└── README.md
```

## Tools & Example Outputs

### 1. `restrictor_flow.py` — Restrictor Choked Flow & Choke RPM
Calculates 1D isentropic choked air mass flow (`Cd`, altitude, temperature), estimates engine choke RPM, and compares theoretical choked output against the 50 kW dyno baseline.

```bash
python3 restrictor_flow.py --diameters 20 19 --cd 0.96 --temp-c 25 --altitude-m 0
```

Sample output:
- **20 mm restrictor**: `71.52 g/s` choked mass flow, `12,740 rpm` estimated choke point, `72.0 kW` ideal peak (`50.0 kW` dyno baseline = `69.4%` utilization).
- **19 mm restrictor**: `64.55 g/s` choked mass flow, `11,498 rpm` estimated choke point, `65.0 kW` ideal peak.

### 2. `runner_plenum_sizing.py` — Runner Wave Tuning & Plenum Helmholtz
Evaluates reflective pressure-wave harmonics, mean piston speed (`14.17 m/s` @ 10,000 rpm), mean runner Mach number (`0.168` @ 10,000 rpm, well below the `0.50` choking threshold), and Helmholtz frequency (`71.9 Hz` for the 200 mm runner + 2150 cc plenum).

```bash
python3 runner_plenum_sizing.py
```

### 3. `fuel_and_drivetrain_check.py` — Injector Demand & Aero Drag Margin
Computes peak per-cylinder fuel demand under choked 20 mm flow (`112.5 cc/min` at AFR 12.8 → `140.6 cc/min` minimum injector rating at 80% max duty cycle) and evaluates aerodynamic drag power across all 6 gears at 10,000 rpm (showing why DRS is required above ~120 kph).

```bash
python3 fuel_and_drivetrain_check.py
```

## Running Unit Tests

```bash
python3 -m unittest discover -s tests -v
```

## Requirements

- Python 3.9+ (standard library only; no external dependencies).

## License

MIT License — see `LICENSE` for details.
