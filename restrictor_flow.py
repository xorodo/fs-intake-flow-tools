#!/usr/bin/env python3
"""
Formula Student / FSAE Intake Restrictor Compressible Flow Calculator.

Models 1D isentropic choked (Mach 1) air mass flow through a circular intake
restrictor (default 20 mm gasoline / 19 mm E85 comparison), estimates the RPM
at which a 4-stroke engine chokes the restrictor, and compares theoretical
choked power against a measured dyno baseline (50 kW @ 10,000 rpm).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

R_AIR = 287.058  # Specific gas constant for dry air [J/(kg*K)]
GAMMA = 1.4      # Ratio of specific heats


def load_baseline() -> dict:
    cfg = Path(__file__).parent / "data" / "cbr600rr_baseline.json"
    if cfg.exists():
        return json.loads(cfg.read_text(encoding="utf-8"))
    return {}


def pressure_at_altitude(altitude_m: float) -> float:
    """ISA barometric approximation for ambient pressure [Pa] up to 11 km."""
    return 101325.0 * ((1.0 - 2.25577e-5 * altitude_m) ** 5.25588)


def calc_choked_flow(
    diameter_mm: float,
    p0_pa: float,
    t0_k: float,
    cd: float = 0.96,
    afr: float = 13.0,
    bsfc_g_kwh: float = 275.0,
) -> dict:
    """Compute choked isentropic mass flow and estimated peak power."""
    if diameter_mm <= 0:
        raise ValueError("Restrictor diameter must be positive.")
    if not (0.0 < cd <= 1.0):
        raise ValueError("Discharge coefficient must be in (0, 1].")

    area_m2 = math.pi * ((diameter_mm / 1000.0) ** 2) / 4.0
    t_crit = t0_k * (2.0 / (GAMMA + 1.0))
    p_crit = p0_pa * ((2.0 / (GAMMA + 1.0)) ** (GAMMA / (GAMMA - 1.0)))
    a_crit = math.sqrt(GAMMA * R_AIR * t_crit)

    choke_factor = math.sqrt(GAMMA / R_AIR) * (
        ((GAMMA + 1.0) / 2.0) ** (-(GAMMA + 1.0) / (2.0 * (GAMMA - 1.0)))
    )
    m_dot_kg_s = cd * area_m2 * (p0_pa / math.sqrt(t0_k)) * choke_factor
    fuel_g_h = (m_dot_kg_s * 1000.0 / afr) * 3600.0
    power_kw = fuel_g_h / bsfc_g_kwh

    return {
        "diameter_mm": diameter_mm,
        "area_mm2": area_m2 * 1e6,
        "m_dot_g_s": m_dot_kg_s * 1000.0,
        "p_crit_kpa": p_crit / 1000.0,
        "t_crit_k": t_crit,
        "a_crit_m_s": a_crit,
        "power_kw": power_kw,
        "power_hp": power_kw * 1.341022,
    }


def estimate_choke_rpm(
    m_dot_choked_kg_s: float,
    displacement_cc: float,
    p0_pa: float,
    t0_k: float,
    volumetric_efficiency: float = 0.95,
) -> float:
    """Estimate 4-stroke engine RPM where naturally aspirated demand reaches choked flow."""
    rho = p0_pa / (R_AIR * t0_k)
    disp_m3 = displacement_cc * 1e-6
    return (m_dot_choked_kg_s * 120.0) / (rho * disp_m3 * volumetric_efficiency)


def main() -> None:
    base = load_baseline()
    eng = base.get("engine", {})
    intake = base.get("intake", {})

    parser = argparse.ArgumentParser(
        description="Formula Student intake restrictor choked mass flow calculator."
    )
    parser.add_argument(
        "-d", "--diameters", type=float, nargs="+",
        default=[intake.get("restrictor_diameter_mm", 20.0), 19.0],
        help="Restrictor throat diameter(s) in mm (default: 20.0 19.0).",
    )
    parser.add_argument("--cd", type=float, default=0.96, help="Discharge coefficient Cd.")
    parser.add_argument("--temp-c", type=float, default=25.0, help="Ambient temperature [C].")
    parser.add_argument("--altitude-m", type=float, default=0.0, help="Elevation [m].")
    parser.add_argument("--afr", type=float, default=13.0, help="Target AFR for power estimate.")
    parser.add_argument("--bsfc", type=float, default=275.0, help="Reference BSFC [g/kWh].")
    parser.add_argument("--disp-cc", type=float, default=eng.get("displacement_cc", 599.0))
    parser.add_argument("--ve", type=float, default=0.95, help="Assumed volumetric efficiency.")
    args = parser.parse_args()

    p0 = pressure_at_altitude(args.altitude_m)
    t0 = args.temp_c + 273.15
    print("=== Formula Student Intake Restrictor Choked Flow Analysis ===")
    print(f"Engine: {eng.get('model', '599 cc I4')} ({args.disp_cc:.0f} cc) | Cd={args.cd:.2f}")
    print(f"Ambient: P0={p0/1000:.2f} kPa (alt {args.altitude_m:.0f} m), T0={args.temp_c:.1f} C\n")

    header = (
        f"{'Dia [mm]':>8} | {'Area [mm2]':>10} | {'m_dot [g/s]':>11} | "
        f"{'Choke RPM':>9} | {'P* [kPa]':>8} | {'Est. Peak Power':>18}"
    )
    print(header)
    print("-" * len(header))

    for d in args.diameters:
        res = calc_choked_flow(d, p0, t0, args.cd, args.afr, args.bsfc)
        choke_rpm = estimate_choke_rpm(res["m_dot_g_s"] / 1000.0, args.disp_cc, p0, t0, args.ve)
        print(
            f"{res['diameter_mm']:8.2f} | {res['area_mm2']:10.2f} | {res['m_dot_g_s']:11.2f} | "
            f"{choke_rpm:9.0f} | {res['p_crit_kpa']:8.2f} | "
            f"{res['power_kw']:5.1f} kW / {res['power_hp']:5.1f} hp"
        )

    dyno_kw = eng.get("peak_power_kw")
    dyno_rpm = eng.get("peak_power_rpm")
    if dyno_kw and dyno_rpm:
        ref = calc_choked_flow(args.diameters[0], p0, t0, args.cd, args.afr, args.bsfc)
        util_pct = (dyno_kw / ref["power_kw"]) * 100.0
        print(
            f"\nBaseline Dyno Reference: {dyno_kw:.1f} kW @ {dyno_rpm:.0f} rpm "
            f"({util_pct:.1f}% of {args.diameters[0]:.0f} mm ideal choked estimate)"
        )


if __name__ == "__main__":
    main()
