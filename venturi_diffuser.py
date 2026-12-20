#!/usr/bin/env python3
"""
Formula Student / FSAE Converging-Diverging Venturi Diffuser Sizing Tool.

Evaluates diffuser cone length, area ratio, ideal pressure recovery (Cp_ideal),
estimated actual pressure recovery (Cp_est), and boundary-layer separation risk
for a 20 mm / 19 mm circular intake restrictor feeding an intake plenum.
"""

from __future__ import annotations

import argparse
import math


def evaluate_diffuser(
    throat_mm: float = 20.0,
    exit_mm: float = 45.0,
    half_angle_deg: float = 5.0,
    diffuser_efficiency: float = 0.82,
) -> dict:
    """Compute conical diffuser geometry and 1D pressure recovery metrics."""
    if throat_mm <= 0 or exit_mm <= throat_mm:
        raise ValueError("Exit diameter must be larger than throat diameter.")
    if not (0.5 <= half_angle_deg <= 20.0):
        raise ValueError("Half-angle must be between 0.5 and 20.0 degrees.")

    area_ratio = (exit_mm / throat_mm) ** 2
    length_mm = (exit_mm - throat_mm) / (2.0 * math.tan(math.radians(half_angle_deg)))
    cp_ideal = 1.0 - (1.0 / (area_ratio ** 2))

    if half_angle_deg <= 7.0:
        eff = diffuser_efficiency
        separation_risk = "Low (attached flow regime)"
    elif half_angle_deg <= 10.0:
        eff = diffuser_efficiency * 0.78
        separation_risk = "Moderate (transitory stall risk)"
    else:
        eff = diffuser_efficiency * 0.55
        separation_risk = "High (likely boundary-layer separation)"

    cp_actual = cp_ideal * eff
    return {
        "throat_mm": throat_mm,
        "exit_mm": exit_mm,
        "half_angle_deg": half_angle_deg,
        "area_ratio": area_ratio,
        "length_mm": length_mm,
        "cp_ideal": cp_ideal,
        "cp_actual": cp_actual,
        "separation_risk": separation_risk,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Formula Student venturi diffuser geometry & pressure recovery tool."
    )
    parser.add_argument("--throat-mm", type=float, default=20.0, help="Restrictor throat diameter [mm].")
    parser.add_argument("--exit-mm", type=float, default=45.0, help="Diffuser exit diameter [mm].")
    parser.add_argument(
        "--angles", type=float, nargs="+", default=[3.5, 5.0, 7.0, 10.0],
        help="Diffuser half-angles [deg] to compare.",
    )
    args = parser.parse_args()

    print("=== Formula Student Venturi Diffuser Sizing & Pressure Recovery ===")
    print(f"Throat: {args.throat_mm:.1f} mm -> Exit: {args.exit_mm:.1f} mm\n")
    print(
        f"{'Half-Angle [deg]':>16} | {'Length [mm]':>11} | {'Area Ratio':>10} | "
        f"{'Cp Ideal':>8} | {'Cp Est.':>7} | {'Separation Risk'}"
    )
    print("-" * 92)
    for ang in args.angles:
        res = evaluate_diffuser(args.throat_mm, args.exit_mm, ang)
        print(
            f"{res['half_angle_deg']:16.1f} | {res['length_mm']:11.1f} | {res['area_ratio']:10.2f} | "
            f"{res['cp_ideal']:8.3f} | {res['cp_actual']:7.3f} | {res['separation_risk']}"
        )


if __name__ == "__main__":
    main()
