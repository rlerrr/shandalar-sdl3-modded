import json
from pathlib import Path
import unittest

import creature_toughness_thresholds_recipes as recipes


class ThresholdTests(unittest.TestCase):
    data = Path(__file__).parent / "data"

    @classmethod
    def setUpClass(cls):
        cls.oracle = json.loads((cls.data / "oracle.json").read_text(encoding="utf8"))["cards"]

    def declaration(self, number):
        path = next((self.data / "cases/cards").glob(f"*/{number:05}-*.json"))
        row = json.loads(path.read_text(encoding="utf8"))
        return row["card"], row["recipes"][0]

    def test_response_order_at_three_toughness(self):
        name, decl = self.declaration(5462)
        shape = recipes.spec(decl, self.oracle[name])
        self.assertEqual(shape["toughness"], "3")
        for seat in (0, 1):
            for mode, response, caster, alive in (("interrupt", "removal", 1 - seat, 0),
                                                   ("rescue", "pump", seat, 1)):
                steps = recipes.scenario(name, 5462, decl, shape, f"{mode}_{seat}")["steps"]
                index = next(i for i, s in enumerate(steps) if s["op"] == "cast_response")
                self.assertEqual(steps[index]["ref"], response)
                self.assertEqual(steps[index - 1], dict(op="choose_target", player=caster, ref="source"))
                end = steps[index + 1:]
                self.assertIn(dict(op="assert_card", ref="source", property="in_play", value=alive), end)
                self.assertIn(dict(op="assert_zone", zone="graveyard", player=seat, value=2 - alive), end)

    def test_surviving_damage_and_toughness_loss(self):
        name, decl = self.declaration(12879)
        shape = recipes.spec(decl, self.oracle[name])
        for mode, stats, damage in (("bolt", 6, 3), ("gasp", 3, 0), ("interrupt", 9, 3), ("rescue", 9, 3)):
            steps = recipes.scenario(name, 12879, decl, shape, mode + "_0")["steps"]
            final = {s["property"]: s["value"] for s in steps if s["op"] == "assert_card"}
            self.assertEqual(final, dict(in_play=1, power=stats, toughness=stats, damage=damage))

    def test_losing_the_last_required_permanent(self):
        for number, witness in ((8748, "Swamp"), (4114, "Ornithopter"), (1029, "Grizzly Bears"),
                                (7136, "Ornithopter"), (4199, "Fervor"), (1573, "Island"), (1958, "Forest")):
            name, decl = self.declaration(number)
            shape = recipes.spec(decl, self.oracle[name])
            for seat in (0, 1):
                variant = f"withdraw_{seat}"
                self.assertIn(variant, decl["variants"])
                case = recipes.scenario(name, number, decl, shape, variant)
                cards = {c["ref"]: c for c in case["setup"]}
                self.assertEqual(cards["support"]["name"], witness)
                self.assertEqual(cards["support"]["player"], seat)
                self.assertEqual(cards["removal"]["name"], "Boomerang")
                steps = case["steps"]
                self.assertIn(dict(op="choose_target", ref="support", player=1 - seat), steps)
                self.assertIn(dict(op="assert_zone_contains", zone="graveyard", player=seat, value=number), steps)

    def test_active_turn_bonus_before_and_after_bolt(self):
        for number, stats in ((12509, (5, 5)), (15197, (5, 3))):
            name, decl = self.declaration(number)
            shape = recipes.spec(decl, self.oracle[name])
            steps = recipes.scenario(name, number, decl, shape, "bolt_1")["steps"]
            checks = [s for s in steps if s["op"] == "assert_card"]
            self.assertEqual(tuple(s["value"] for s in checks[1:3]), stats)
            self.assertEqual(checks[4]["value"], int(stats[1] > 3))

    def test_oracle_changes_require_review(self):
        name, decl = self.declaration(11303)
        for change in (dict(toughness="2"), dict(power="*"), dict(oracle_text="Indestructible")):
            with self.assertRaises(ValueError):
                recipes.spec(decl, dict(self.oracle[name], **change))
