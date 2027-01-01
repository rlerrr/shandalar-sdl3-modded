import json
from pathlib import Path
import unittest

import hybrid_counter_payment_recipes as hybrid


class HybridPaymentTests(unittest.TestCase):
    data = Path(__file__).parent / "data"

    @classmethod
    def setUpClass(cls):
        cls.oracle = json.loads((cls.data / "oracle.json").read_text(encoding="utf8"))["cards"]

    def test_triple_symbol(self):
        shape = hybrid.parameters(self.oracle["Boros Reckoner"])
        self.assertEqual(shape["payments"], ["{W}{W}{W}", "{R}{W}{W}", "{R}{R}{W}", "{R}{R}{R}"])
        self.assertEqual(len(hybrid.variants(shape)), 8)

    def test_fixed_pips_preserved(self):
        shape = hybrid.parameters(self.oracle["Arsenal Thresher"])
        self.assertEqual(shape["payments"], ["{2}{U}{B}", "{2}{U}{W}"])

    def test_exact_funding(self):
        name = "Invert the Skies"
        path = next((self.data / "cases/cards").glob("*/09813-*.json"))
        decl = json.loads(path.read_text(encoding="utf8"))["recipes"][0]
        shape = hybrid.spec(decl, self.oracle[name])
        for variant in decl["variants"]:
            seat = int(variant[-1])
            steps = hybrid.scenario(name, 9813, decl, shape, variant)["steps"]
            mana = [s["value"] for s in steps if s["op"] == "set_mana" and s["player"] == seat]
            green = int(variant.startswith("split1"))
            self.assertEqual(mana, [3, 0, 1 - green, green, 0, 0])
            self.assertIn(dict(op="choose_dialog", player=seat, value=green), steps)

    def test_reject_other_costs(self):
        for name in ("Reaper King", "Vault Skirge", "Dawnglow Infusion", "Vexing Shusher"):
            with self.assertRaises(ValueError):
                hybrid.parameters(self.oracle[name])
