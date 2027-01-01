import json
from pathlib import Path
import unittest

import creature_counter_destinations_recipes as recipes


class CounterDestinationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = Path(__file__).parent / "data"
        cls.oracle = json.loads((data / "oracle.json").read_text(encoding="utf8"))["cards"]
        path = next((data / "cases/cards").glob("*/11162-*.json"))
        cls.decl = json.loads(path.read_text(encoding="utf8"))["recipes"][0]

    def test_counter_destinations_and_draws(self):
        name = "Primeval Titan"
        shape = recipes.spec(self.decl, self.oracle[name])
        self.assertEqual(len(self.decl["variants"]), 8)
        for mode, answer, zone, draws in (("exclude", "Exclude", "graveyard", True),
                                          ("remand", "Remand", "hand", True),
                                          ("lapse", "Memory Lapse", "library", False),
                                          ("dissipate", "Dissipate", "exile", False)):
            for seat in (0, 1):
                variant = f"{mode}_{seat}"
                with self.subTest(variant=variant):
                    self.assertIn(variant, self.decl["variants"])
                    case = recipes.scenario(name, 11162, self.decl, shape, variant)
                    cards = {c["ref"]: c for c in case["setup"]}
                    self.assertEqual(cards["answer"]["name"], answer)
                    self.assertEqual(cards["answer"]["player"], 1 - seat)
                    steps = case["steps"]
                    ops = [s["op"] for s in steps]
                    self.assertLess(ops.index("cast_response"), ops.index("resolve_response"))
                    self.assertNotIn("resolve", ops)
                    if zone == "library":
                        for index, number in enumerate((11162, 91)):
                            self.assertIn(dict(op="assert_zone_card", player=seat, zone=zone,
                                               index=index, value=number), steps)
                    else:
                        self.assertIn(dict(op="assert_zone_contains", player=seat, zone=zone, value=11162), steps)
                    self.assertIn(dict(op="assert_zone_contains", player=1 - seat,
                                       zone="hand" if draws else "library", value=126), steps)

    def test_requires_review(self):
        record = self.oracle["Primeval Titan"]
        for change in (dict(mana_cost="{X}"), dict(type_line="Sorcery"), dict(oracle_text="Flying")):
            with self.assertRaises(ValueError):
                recipes.spec(self.decl, dict(record, **change))
        with self.assertRaises(ValueError):
            recipes.parameters(dict(record, oracle_text="This spell can't be countered."))
