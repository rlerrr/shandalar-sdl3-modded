import json
from pathlib import Path
import unittest

import land_play_limits_recipes as lands


class LandPlayTests(unittest.TestCase):
    data = Path(__file__).parent / "data"

    @classmethod
    def setUpClass(cls):
        cls.oracle = json.loads((cls.data / "oracle.json").read_text(encoding="utf8"))["cards"]

    def steps(self, number, variant):
        path = next((self.data / "cases/cards").glob(f"*/{number:05}-*.json"))
        row = json.loads(path.read_text(encoding="utf8"))
        decl, name = row["recipes"][0], row["card"]
        shape = lands.spec(decl, self.oracle[name])
        self.assertIn(variant, decl["variants"])
        rows = {n: {"csvid": i} for n, i in (("Plains", 188), ("Boomerang", 585), ("Stone Rain", 236))}
        return lands.scenario(name, number, decl, shape, variant, rows)["steps"]

    def test_play_limits(self):
        for seat in (0, 1):
            for mode, expected in (("spent", [1, 0]), ("offturn", [0]), ("bounce", [1, 0, 0])):
                steps = self.steps(403, f"{mode}_{seat}")
                self.assertEqual([s["value"] for s in steps if s["op"] == "play_land"], expected)
                self.assertEqual(steps[0]["player"], 1 - seat if mode == "offturn" else seat)

    def test_replacement_without_payment(self):
        for number in (2309, 3002):
            steps = self.steps(number, "play_0")
            self.assertIn(dict(op="assert_zone_contains", player=0, zone="graveyard", value=number), steps)
            self.assertIn(dict(op="play_land", ref="reserve", value=0), steps)

    def test_entry_effects(self):
        self.assertIn(dict(op="assert_card", ref="source", property="tapped", value=1),
                      self.steps(9153, "play_0"))
        for mode, life in (("play", 21), ("spent", 20), ("offturn", 20)):
            self.assertIn(dict(op="assert_life", player=1, value=life), self.steps(17107, f"{mode}_1"))
