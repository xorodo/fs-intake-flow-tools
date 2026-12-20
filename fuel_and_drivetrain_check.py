#!/usr/bin/env python3
"""
Formula Student Fuel Injector Demand & Drivetrain / Aero Speed Check.

1. Computes per-cylinder fuel flow demand (cc/min) at choked 20 mm
   restrictor air flow for 4x Denso injectors at 3.45 bar fuel pressure.
2. Evaluates 6-speed gearbox effective ratios and aerodynamic drag power
   (Cd=1.38, A=1.35 m^2) across all gears at 10,000 rpm.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from restrictor_flow import calc_choked_flow

GASOLINE_DENSITY_G_CC = 0.745  # Typical pump gasoline density at ~20 C [g/cc]


def load_baseline() -> dict:
    cfg = Path(__file__).parent / "data" / "cbr600rr_baseline.json"
    return json.loads(cfg.read_text(encoding="utf-8"))


def injector_flow_demand_cc_min(
    air_mass_flow_g_s: float,
    cylinders: int,
    afr: float = 12.8,
    max_duty_cycle: float = 0.80,
) -> tuple[float, float]:
    """Return (actual fuel flow per cylinder [cc/min], minimum injector rating [cc/min])."""
    total_fuel_g_s = air_mass_flow_g_s / afr
    per_cyl_g_s = total_fuel_g_s / cylinders
    per_cyl_cc_min = (per_cyl_g_s / GASOLINE_DENSITY_G_CC) * 60.0
    min_injector_cc_min = per_cyl_cc_min / max_duty_cycle
    return per_cyl_cc_min, min_injector_cc_min


def aero_drag_power_kw(speed_kph: float, rho: float, cd: float, area_m2: float) -> float:
    """Compute aerodynamic drag power [kW] = 0.5 * rho * Cd * A * v^3."""
    v = speed_kph / 3.6
    return 0.5 * rho * cd * area_m2 * (v ** 3) / 1000.0


def main() -> None:
    base = load_baseline()
    eng = base["engine"]
    intake = base["intake"]
    dt = base["drivetrain"]
    aero = base["aero_and_mass"]

    flow = calc_choked_flow(
        diameter_mm=intake["restrictor_diameter_mm"],
        p0_pa=101325.0,
        t0_k=298.15,
        cd=0.96,
    )
    cc_min, min_inj = injector_flow_demand_cc_min(
        flow["m_dot_g_s"], eng["cylinders"], afr=12.8, max_duty_cycle=0.80
    )

    print("=== Fuel Injector Sizing Check (Choked 20 mm Restrictor) ===")
    print(f"Choked Air Flow: {flow['m_dot_g_s']:.2f} g/s | Fuel Pressure: {intake['fuel_pressure_bar']:.2f} bar")
    print(f"Peak Fuel Demand per Cylinder (AFR 12.8): {cc_min:.1f} cc/min")
    print(f"Recommended Min Injector Rating (@ 80% max duty cycle): {min_inj:.1f} cc/min\n")

    tire_circ_m = math.pi * (dt["tire_outer_diameter_in"] * 0.0254)
    rpm_max = eng["peak_power_rpm"]
    print("=== 6-Speed Drivetrain & Aero Drag Power @ 10,000 RPM ===")
    print(f"{'Gear':>4} | {'Speed [kph]':>11} | {'Overall Ratio':>13} | {'Aero Drag [kW]':>14} | {'Power Margin [kW]':>17}")
    print("-" * 70)
    for gear, speed_kph in dt["gear_speeds_kph_at_10000rpm"].items():
        wheel_rpm = (speed_kph * 1000.0 / 60.0) / tire_circ_m
        overall_ratio = rpm_max / wheel_rpm
        drag_kw = aero_drag_power_kw(speed_kph, aero["air_density_kg_m3"], aero["cd"], aero["ref_area_m2"])
        margin_kw = eng["peak_power_kw"] - drag_kw
        print(
            f"{gear:>4} | {speed_kph:11.1f} | {overall_ratio:13.2f} | {drag_kw:14.2f} | {margin_kw:17.2f}"
        )


if __name__ == "__main__":
    main()
