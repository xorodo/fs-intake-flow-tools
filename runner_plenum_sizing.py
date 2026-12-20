#!/usr/bin/env python3
"""
Formula Student / FSAE Intake Runner & Plenum Preliminary Sizing Tool.

Evaluates reflective pressure wave runner lengths, mean runner gas velocity
and Mach number, mean piston speed, and plenum Helmholtz resonance against
the Honda CBR600RR baseline (599 cc, 2150 cc plenum, 200 mm runner, 32 mm ETC).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

R_AIR = 287.058
GAMMA = 1.4


def load_baseline() -> dict:
    cfg = Path(__file__).parent / "data" / "cbr600rr_baseline.json"
    if cfg.exists():
        return json.loads(cfg.read_text(encoding="utf-8"))
    return {}


def speed_of_sound(temp_c: float) -> float:
    return math.sqrt(GAMMA * R_AIR * (temp_c + 273.15))


def mean_piston_speed(stroke_mm: float, rpm: float) -> float:
    """Mean piston speed [m/s] = 2 * stroke[m] * RPM / 60."""
    return 2.0 * (stroke_mm / 1000.0) * rpm / 60.0


def runner_length_mm(rpm: float, duration_deg: float, order: int, temp_c: float = 35.0) -> float:
    """Reflective pressure wave intake tract length [mm] for a given harmonic order."""
    a = speed_of_sound(temp_c)
    return (a * (720.0 - duration_deg)) / (24.0 * rpm * order) * 1000.0


def tuned_rpm_for_length(length_mm: float, duration_deg: float, order: int, temp_c: float = 35.0) -> float:
    """Inverse calculation: target RPM tuned by a given runner length [mm]."""
    a = speed_of_sound(temp_c)
    return (a * (720.0 - duration_deg)) / (24.0 * (length_mm / 1000.0) * order)


def mean_runner_mach(
    disp_cc: float,
    cylinders: int,
    runner_id_mm: float,
    rpm: float,
    ve: float = 0.95,
    temp_c: float = 35.0,
) -> tuple[float, float]:
    """Mean intake runner gas velocity [m/s] and Mach number during intake stroke."""
    cyl_m3 = (disp_cc / cylinders) * 1e-6
    vol_flow = (cyl_m3 * ve) / (30.0 / rpm)
    area = math.pi * ((runner_id_mm / 1000.0) ** 2) / 4.0
    vel = vol_flow / area
    return vel, vel / speed_of_sound(temp_c)


def helmholtz_hz(runner_id_mm: float, length_mm: float, plenum_cc: float, temp_c: float = 35.0) -> float:
    """Single-runner Helmholtz resonance frequency [Hz] with flanged end correction."""
    a = speed_of_sound(temp_c)
    area = math.pi * ((runner_id_mm / 1000.0) ** 2) / 4.0
    eff_len = (length_mm + 0.85 * runner_id_mm) / 1000.0
    vol_m3 = plenum_cc * 1e-6
    return (a / (2.0 * math.pi)) * math.sqrt(area / (vol_m3 * eff_len))


def main() -> None:
    base = load_baseline()
    eng = base.get("engine", {})
    intake = base.get("intake", {})

    parser = argparse.ArgumentParser(description="FS intake runner & plenum sizing tool.")
    parser.add_argument("--disp-cc", type=float, default=eng.get("displacement_cc", 599.0))
    parser.add_argument("--cylinders", type=int, default=eng.get("cylinders", 4))
    parser.add_argument("--stroke-mm", type=float, default=eng.get("stroke_mm", 42.5))
    parser.add_argument("--rpm", type=float, default=eng.get("peak_torque_rpm", 8000.0))
    parser.add_argument("--peak-power-rpm", type=float, default=eng.get("peak_power_rpm", 10000.0))
    parser.add_argument("--runner-id", type=float, default=intake.get("runner_id_mm", 32.0))
    parser.add_argument("--runner-len", type=float, default=intake.get("runner_length_mm", 200.0))
    parser.add_argument("--plenum-cc", type=float, default=intake.get("plenum_volume_cc", 2150.0))
    parser.add_argument("--duration", type=float, default=240.0)
    parser.add_argument("--temp-c", type=float, default=35.0)
    args = parser.parse_args()

    vel_tq, mach_tq = mean_runner_mach(args.disp_cc, args.cylinders, args.runner_id, args.rpm, temp_c=args.temp_c)
    vel_pw, mach_pw = mean_runner_mach(args.disp_cc, args.cylinders, args.runner_id, args.peak_power_rpm, temp_c=args.temp_c)
    mps_pw = mean_piston_speed(args.stroke_mm, args.peak_power_rpm)
    f_h_actual = helmholtz_hz(args.runner_id, args.runner_len, args.plenum_cc, args.temp_c)

    print("=== Formula Student Intake Runner & Plenum Sizing ===")
    print(
        f"Engine: {args.disp_cc:.0f} cc ({args.cylinders}-cyl, stroke {args.stroke_mm:.1f} mm) | "
        f"Plenum: {args.plenum_cc:.0f} cc ({args.plenum_cc / args.disp_cc:.2f}x disp)"
    )
    print(f"Mean Piston Speed @ {args.peak_power_rpm:.0f} rpm: {mps_pw:.2f} m/s")
    print(
        f"Runner Gas Velocity (ID {args.runner_id:.1f} mm): "
        f"{vel_tq:.1f} m/s (Mach {mach_tq:.3f}) @ {args.rpm:.0f} rpm | "
        f"{vel_pw:.1f} m/s (Mach {mach_pw:.3f}) @ {args.peak_power_rpm:.0f} rpm"
    )
    print(f"Baseline {args.runner_len:.0f} mm Runner Helmholtz Freq: {f_h_actual:.1f} Hz\n")

    print(f"{'Harmonic':>8} | {'Target Len @ ' + str(int(args.rpm)) + ' rpm [mm]':>26} | {'Tuned RPM for ' + str(int(args.runner_len)) + ' mm':>22}")
    print("-" * 64)
    for order in (2, 3, 4):
        l_target = runner_length_mm(args.rpm, args.duration, order, args.temp_c)
        rpm_tuned = tuned_rpm_for_length(args.runner_len, args.duration, order, args.temp_c)
        print(f"{order:>8} | {l_target:26.1f} | {rpm_tuned:22.0f}")


if __name__ == "__main__":
    main()
