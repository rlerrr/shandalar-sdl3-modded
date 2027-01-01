import json
from pathlib import Path
import unittest

import tap_ability_access_recipes as access


class TapAbilityAccessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = Path(__file__).parent / "data"
        cls.cards = data / "cases" / "cards"
        cls.oracle = json.loads((data / "oracle.json").read_text(encoding="utf8"))["cards"]

    def declaration(self, csvid):
        path = next(self.cards.glob(f"*/{csvid:05}-*.json"))
        doc = json.loads(path.read_text())
        return doc["card"], doc["recipes"][0]

    def case(self, csvid, variant):
        name, decl = self.declaration(csvid)
        shape = access.spec(decl, self.oracle[name])
        self.assertIn(variant, decl["variants"])
        return access.scenario(name, csvid, decl, shape, variant)

    def test_matrix_and_removal_affect_both_seats(self):
        for seat in (0, 1):
            case = self.case(99, f"matrix_{seat}")
            places = {c["ref"]: c["player"] for c in case["setup"]}
            self.assertEqual((places["source"], places["control"]), (seat, 1-seat))
            steps = case["steps"]
            self.assertEqual([s["ref"] for s in steps if s["op"] == "cast"], ["matrix", "removal"])
            for ref in ("control", "source"):
                self.assertEqual([s["value"] for s in steps if s["op"] == "can_activate"
                                  and s["ref"] == ref], [1, 0, 1])

    def test_one_symbol_short_then_exact_multicolor_cost(self):
        steps = self.case(811, "short_0")["steps"]
        mana = [0] * 6
        observations = []
        for step in steps:
            if step["op"] == "set_mana":
                mana[step["color"]] = step["value"]
            if step["op"] == "can_activate":
                observations.append((mana.copy(), step["value"]))
        self.assertEqual(observations, [([0, 1, 1, 0, 1, 0], 0), ([0, 2, 1, 0, 1, 0], 1)])

    def test_haste_only_bypasses_sickness(self):
        for csvid, mode, result in ((9680, "fresh", 1), (9680, "tapped", 0), (425, "fresh", 0)):
            case = self.case(csvid, f"{mode}_0")
            self.assertIn(dict(op="can_activate", ref="source", value=result), case["steps"])

    def test_oracle_and_variant_drift(self):
        name, decl = self.declaration(99)
        self.assertEqual(decl["variants"], ["matrix_0", "matrix_1", "tapped_0", "tapped_1"])
        with self.assertRaises(ValueError):
            access.spec(dict(decl, variants=["matrix_0"]), self.oracle[name])
        with self.assertRaises(ValueError):
            access.spec(decl, dict(self.oracle[name], oracle_text="{T}: Add {G}."))
