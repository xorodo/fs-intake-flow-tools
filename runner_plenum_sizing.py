#!/usr/bin/env python3
"""Formula Student / FSAE Intake Runner & Plenum Preliminary Sizing Tool."""

import argparse
import math

R_AIR = 287.058
GAMMA = 1.4


def speed_of_sound(temp_c: float) -> float:
    return math.sqrt(GAMMA * R_AIR * (temp_c + 273.15))


def runner_length_mm(rpm: float, duration_deg: float, order: int, temp_c: float) -> float:
    a = speed_of_sound(temp_c)
    return (a * (720.0 - duration_deg)) / (24.0 * rpm * order) * 1000.0


def mean_runner_mach(disp_cc: float, cylinders: int, runner_id_mm: float, rpm: float, temp_c: float):
    cyl_m3 = (disp_cc / cylinders) * 1e-6
    vol_flow = (cyl_m3 * 0.95) / (30.0 / rpm)
    area = math.pi * ((runner_id_mm / 1000.0) ** 2) / 4.0
    vel = vol_flow / area
    return vel, vel / speed_of_sound(temp_c)


def helmholtz_hz(runner_id_mm: float, length_mm: float, plenum_l: float, temp_c: float) -> float:
    a = speed_of_sound(temp_c)
    area = math.pi * ((runner_id_mm / 1000.0) ** 2) / 4.0
    eff_len = (length_mm + 0.85 * runner_id_mm) / 1000.0
    return (a / (2.0 * math.pi)) * math.sqrt(area / ((plenum_l * 1e-3) * eff_len))


def main() -> None:
    parser = argparse.ArgumentParser(description="FS intake runner & plenum preliminary sizing tool.")
    parser.add_argument("--disp-cc", type=float, default=599.0)
    parser.add_argument("--cylinders", type=int, default=4)
    parser.add_argument("--rpm", type=float, default=9500.0)
    parser.add_argument("--runner-id", type=float, default=32.0)
    parser.add_argument("--duration", type=float, default=240.0)
    parser.add_argument("--plenum-l", type=float, default=2.4)
    parser.add_argument("--temp-c", type=float, default=35.0)
    args = parser.parse_args()

    vel, mach = mean_runner_mach(args.disp_cc, args.cylinders, args.runner_id, args.rpm, args.temp_c)
    print(f"Engine: {args.disp_cc:.0f} cc ({args.cylinders}-cyl), RPM: {args.rpm:.0f}, Runner ID: {args.runner_id:.1f} mm")
    print(f"Plenum Ratio: {args.plenum_l / (args.disp_cc / 1000.0):.2f}x | Mean Gas Velocity: {vel:.1f} m/s (Mach {mach:.3f})")
    print(f"{'Harmonic':>10} | {'Est. Runner Length [mm]':>24} | {'Helmholtz Freq [Hz]':>20}")
    print("-" * 60)
    for order in (2, 3, 4):
        l_mm = runner_length_mm(args.rpm, args.duration, order, args.temp_c)
        f_h = helmholtz_hz(args.runner_id, l_mm, args.plenum_l, args.temp_c)
        print(f"{order:>10} | {l_mm:24.1f} | {f_h:20.1f}")


if __name__ == "__main__":
    main()
