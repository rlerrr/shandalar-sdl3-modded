import json
from pathlib import Path
import unittest

import variable_creature_entry_recipes as recipes


class VariableCreatureTests(unittest.TestCase):
    data = Path(__file__).parent / "data"

    @classmethod
    def setUpClass(cls):
        cls.oracle = json.loads((cls.data / "oracle.json").read_text(encoding="utf8"))["cards"]

    def steps(self, number, variant):
        path = next((self.data / "cases/cards").glob(f"*/{number:05}-*.json"))
        row = json.loads(path.read_text(encoding="utf8"))
        name, decl = row["card"], row["recipes"][0]
        shape = recipes.spec(decl, self.oracle[name])
        self.assertIn(variant, decl["variants"])
        return recipes.scenario(name, number, decl, shape, variant)["steps"]

    def test_zero_toughness(self):
        self.assertIn(dict(op="assert_zone_contains", player=0, zone="graveyard", value=5585),
                      self.steps(5585, "x0_0"))
        self.assertIn(dict(op="assert_card", ref="source", property="toughness", value=2),
                      self.steps(14036, "x0_0"))

    def test_distinct_counter_rules(self):
        for number, count in ((5585, 4), (19307, 2), (19097, 7)):
            self.assertIn(dict(op="assert_counter", ref="source", counter_kind="plus1", value=count),
                          self.steps(number, "x4_0"))
        steps = self.steps(1865, "x3_1")
        self.assertIn(dict(op="assert_card", ref="source", property="power", value=3), steps)
        self.assertIn(dict(op="assert_card", ref="source", property="toughness", value=1), steps)

    def test_cancel_restores_pool(self):
        steps = self.steps(3419, "cancel3_0")
        self.assertEqual(sum(s["op"] == "choose_mana" for s in steps), 3)
        self.assertIn(dict(op="assert_mana", player=0, color=0, value=3), steps)
        self.assertNotIn("resolve", [s["op"] for s in steps])

    def test_krasis_rounds_down(self):
        for x in (1, 3, 4):
            steps = self.steps(19655, f"x{x}_1")
            self.assertIn(dict(op="assert_life", player=1, value=20 + x // 2), steps)
            self.assertIn(dict(op="assert_zone", player=1, zone="hand", value=x // 2), steps)
