#!/usr/bin/env python3
"""Formula Student / FSAE Intake Restrictor Choked Flow Calculator."""

import argparse
import math

R_AIR = 287.058  # J/(kg*K)
GAMMA = 1.4


def pressure_at_altitude(altitude_m: float) -> float:
    return 101325.0 * ((1.0 - 2.25577e-5 * altitude_m) ** 5.25588)


def calc_choked_flow(diameter_mm: float, p0_pa: float, t0_k: float, cd: float, afr: float, bsfc: float):
    area_m2 = math.pi * ((diameter_mm / 1000.0) ** 2) / 4.0
    t_crit = t0_k * (2.0 / (GAMMA + 1.0))
    p_crit = p0_pa * ((2.0 / (GAMMA + 1.0)) ** (GAMMA / (GAMMA - 1.0)))
    a_crit = math.sqrt(GAMMA * R_AIR * t_crit)
    choke_factor = math.sqrt(GAMMA / R_AIR) * (
        ((GAMMA + 1.0) / 2.0) ** (-(GAMMA + 1.0) / (2.0 * (GAMMA - 1.0)))
    )
    m_dot_kg_s = cd * area_m2 * (p0_pa / math.sqrt(t0_k)) * choke_factor
    fuel_g_h = (m_dot_kg_s * 1000.0 / afr) * 3600.0
    power_kw = fuel_g_h / bsfc
    return area_m2 * 1e6, m_dot_kg_s * 1000.0, p_crit / 1000.0, a_crit, power_kw, power_kw * 1.341022


def main() -> None:
    parser = argparse.ArgumentParser(description="FS intake restrictor choked mass flow calculator.")
    parser.add_argument("-d", "--diameters", type=float, nargs="+", default=[20.0, 19.0])
    parser.add_argument("--cd", type=float, default=0.96)
    parser.add_argument("--temp-c", type=float, default=25.0)
    parser.add_argument("--altitude-m", type=float, default=0.0)
    parser.add_argument("--afr", type=float, default=13.0)
    parser.add_argument("--bsfc", type=float, default=275.0)
    args = parser.parse_args()

    p0 = pressure_at_altitude(args.altitude_m)
    t0 = args.temp_c + 273.15
    print(f"Ambient: P0={p0/1000:.2f} kPa, T0={args.temp_c:.1f} C, Cd={args.cd:.2f}")
    print(f"{'Dia [mm]':>8} | {'Area [mm2]':>10} | {'m_dot [g/s]':>11} | {'P* [kPa]':>8} | {'a* [m/s]':>8} | {'Est. Power':>18}")
    print("-" * 76)
    for d in args.diameters:
        area, mdot, pcrit, acrit, kw, hp = calc_choked_flow(d, p0, t0, args.cd, args.afr, args.bsfc)
        print(f"{d:8.2f} | {area:10.2f} | {mdot:11.2f} | {pcrit:8.2f} | {acrit:8.2f} | {kw:5.1f} kW / {hp:5.1f} hp")


if __name__ == "__main__":
    main()
