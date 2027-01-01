import json
from pathlib import Path
import unittest

import permanent_removal_timing_recipes as recipes


class PermanentRemovalTests(unittest.TestCase):
    data = Path(__file__).parent / "data"

    @classmethod
    def setUpClass(cls):
        cls.oracle = json.loads((cls.data / "oracle.json").read_text(encoding="utf8"))["cards"]

    def declaration(self, number):
        path = next((self.data / "cases/cards").glob(f"*/{number:05}-*.json"))
        row = json.loads(path.read_text(encoding="utf8"))
        return row["card"], row["recipes"][0]

    def test_timing_and_owner_zones(self):
        for number in (3302, 6872, 10848):
            name, decl = self.declaration(number)
            shape = recipes.spec(decl, self.oracle[name])
            self.assertEqual(len(decl["variants"]), 6)
            for variant in decl["variants"]:
                with self.subTest(card=name, variant=variant):
                    mode, seat = variant.split("_")
                    owner = int(seat)
                    case = recipes.scenario(name, number, decl, shape, variant)
                    source, answer = case["setup"]
                    self.assertEqual((source["player"], answer["player"]), (owner, 1 - owner))
                    steps = case["steps"]
                    ops = [s["op"] for s in steps]
                    self.assertEqual("require_can_cast" in ops, name == "Terra Eternal")
                    self.assertIn(dict(op="cast", ref="source", value=1), steps)
                    if mode == "counter":
                        self.assertEqual(answer["name"], "Annul")
                        self.assertIn("cast_response", ops)
                        self.assertNotIn("resolve", ops)
                    else:
                        self.assertEqual(answer["name"], "Boomerang" if mode == "bounce" else "Disenchant")
                        self.assertLess(ops.index("resolve"), ops.index("choose_target"))
                        self.assertEqual(ops.count("resolve"), 2)
                    zone = "hand" if mode == "bounce" else "graveyard"
                    if mode == "destroy" and name == "Darksteel Forge":
                        zone = "battlefield"
                    self.assertIn(dict(op="assert_zone", zone=zone, player=owner, value=1), steps)

    def test_raiding_party_excludes_white_removal(self):
        name, decl = self.declaration(1814)
        shape = recipes.spec(decl, self.oracle[name])
        for seat in (0, 1):
            steps = recipes.scenario(name, 1814, decl, shape, f"destroy_{seat}")["steps"]
            self.assertIn(dict(op="require_can_cast", ref="answer", value=0), steps)
            self.assertNotIn("choose_target", [s["op"] for s in steps])
            self.assertIn(dict(op="assert_zone_contains", player=1 - seat, zone="hand", value=64), steps)

    def test_rejects_stale_expectations(self):
        name, decl = self.declaration(6872)
        record = self.oracle[name]
        with self.assertRaises(ValueError):
            recipes.spec(dict(decl, params=dict(decl["params"], survives_destroy=False)), record)
        for change in (dict(type_line="Artifact Creature"), dict(mana_cost="{X}"), dict(oracle_text="")):
            with self.assertRaises(ValueError):
                recipes.spec(decl, dict(record, **change))
