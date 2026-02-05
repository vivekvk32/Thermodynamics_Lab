import unittest

from app import create_app
from app.extensions import db
from app.models import Experiment
from app.utils import calculate_forced_convection


class TestForcedConvection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.ctx = cls.app.app_context()
        cls.ctx.push()
        db.create_all()

        exp = Experiment.query.filter_by(slug='forced-convection-horizontal-tube').first()
        if not exp:
            exp = Experiment(
                slug='forced-convection-horizontal-tube',
                title='Heat Transfer Through Forced Convection (Horizontal Tube)',
                content={
                    "constants": {
                        "do": {"value": 0.032, "unit": "m", "desc": "Outer Diameter (do)"},
                        "di": {"value": 0.027, "unit": "m", "desc": "Inner Diameter (di)"},
                        "L": {"value": 0.61, "unit": "m", "desc": "Test Length (L)"},
                        "d_orifice": {"value": 0.016, "unit": "m", "desc": "Orifice Diameter"},
                        "Cd": {"value": 0.62, "unit": "-", "desc": "Discharge Coefficient"},
                        "rho_water": {"value": 1000, "unit": "kg/m^3", "desc": "Density of Water"},
                        "g": {"value": 9.81, "unit": "m/s^2", "desc": "Acceleration due to gravity"},
                    }
                }
            )
            db.session.add(exp)
            db.session.commit()

    @classmethod
    def tearDownClass(cls):
        cls.ctx.pop()

    def test_forced_convection_manual_complete(self):
        inputs = {
            "air_props_mode": "manual",
            "rho_air": 1.1,
            "cp_air": 1007,
            "k_air": 0.026,
            "mu_air": 1.9e-5,
            "nu_air": 1.7e-5,
            "pr_air": 0.7,
            "observations": [
                {
                    "trial": 1,
                    "v": 80,
                    "i": 1.5,
                    "hw": 0.02,
                    "hw_unit": "m",
                    "t1": 30,
                    "t2": 80,
                    "t3": 82,
                    "t4": 79,
                    "t5": 81,
                    "t6": 35,
                }
            ]
        }
        calc = calculate_forced_convection("forced-convection-horizontal-tube", inputs)
        trial = calc["results"]["trials"][0]

        self.assertGreater(trial["q"], 0)
        self.assertGreater(trial["q_flow"], 0)
        self.assertGreater(trial["v_air"], 0)
        self.assertGreater(trial["re"], 0)
        self.assertIsNotNone(trial["nu_nusselt"])
        self.assertIsNotNone(trial["h_exp"])
        self.assertIsNotNone(trial["h_theoretical"])

    def test_forced_convection_manual_missing_rho(self):
        inputs = {
            "air_props_mode": "manual",
            "cp_air": 1007,
            "k_air": 0.026,
            "mu_air": 1.9e-5,
            "nu_air": 1.7e-5,
            "pr_air": 0.7,
            "observations": [
                {
                    "trial": 1,
                    "v": 80,
                    "i": 1.5,
                    "hw": 0.02,
                    "hw_unit": "m",
                    "t1": 30,
                    "t2": 80,
                    "t3": 82,
                    "t4": 79,
                    "t5": 81,
                    "t6": 35,
                }
            ]
        }
        calc = calculate_forced_convection("forced-convection-horizontal-tube", inputs)
        warnings = calc.get("warnings", [])
        self.assertTrue(any("rho_air" in w for w in warnings))


if __name__ == '__main__':
    unittest.main()
