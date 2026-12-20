import unittest

from fuel_and_drivetrain_check import aero_drag_power_kw, injector_flow_demand_cc_min
from restrictor_flow import calc_choked_flow, estimate_choke_rpm, pressure_at_altitude
from runner_plenum_sizing import helmholtz_hz, mean_piston_speed, mean_runner_mach, runner_length_mm
from venturi_diffuser import evaluate_diffuser


class TestIntakeFlowTools(unittest.TestCase):
    def test_20mm_restrictor_choked_flow(self):
        res = calc_choked_flow(20.0, 101325.0, 298.15, cd=0.96)
        self.assertAlmostEqual(res["m_dot_g_s"], 71.52, places=1)
        self.assertAlmostEqual(res["p_crit_kpa"], 53.53, places=1)

    def test_19mm_less_than_20mm(self):
        r20 = calc_choked_flow(20.0, 101325.0, 298.15)
        r19 = calc_choked_flow(19.0, 101325.0, 298.15)
        self.assertLess(r19["m_dot_g_s"], r20["m_dot_g_s"])

    def test_altitude_reduces_pressure(self):
        self.assertLess(pressure_at_altitude(1000.0), pressure_at_altitude(0.0))

    def test_choke_rpm_cbr600rr(self):
        res = calc_choked_flow(20.0, 101325.0, 298.15, cd=0.96)
        rpm = estimate_choke_rpm(res["m_dot_g_s"] / 1000.0, 599.0, 101325.0, 298.15, 0.95)
        self.assertGreater(rpm, 10000.0)
        self.assertLess(rpm, 15000.0)

    def test_runner_and_plenum_baseline(self):
        vel, mach = mean_runner_mach(599.0, 4, 32.0, 10000.0)
        self.assertLess(mach, 0.50)
        self.assertAlmostEqual(mean_piston_speed(42.5, 10000.0), 14.17, places=2)
        self.assertGreater(runner_length_mm(8000.0, 240.0, 3), 200.0)
        self.assertGreater(helmholtz_hz(32.0, 200.0, 2150.0), 50.0)

    def test_fuel_and_aero_checks(self):
        cc_min, min_inj = injector_flow_demand_cc_min(71.52, 4, afr=12.8, max_duty_cycle=0.80)
        self.assertGreater(min_inj, cc_min)
        drag_80 = aero_drag_power_kw(80.0, 1.162, 1.38, 1.35)
        self.assertAlmostEqual(drag_80, 11.88, places=1)

    def test_venturi_diffuser_recovery_and_separation(self):
        low = evaluate_diffuser(20.0, 45.0, 5.0)
        high = evaluate_diffuser(20.0, 45.0, 12.0)
        self.assertGreater(low["cp_actual"], high["cp_actual"])
        self.assertIn("Low", low["separation_risk"])
        self.assertIn("High", high["separation_risk"])
        self.assertGreater(low["length_mm"], high["length_mm"])


if __name__ == "__main__":
    unittest.main()
