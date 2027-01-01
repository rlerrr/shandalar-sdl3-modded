import json
from pathlib import Path
import unittest

import single_target_responses_recipes as recipes


class ResponseTests(unittest.TestCase):
    data = Path(__file__).parent / "data"

    @classmethod
    def setUpClass(cls):
        cls.oracle = json.loads((cls.data / "oracle.json").read_text(encoding="utf8"))["cards"]

    def declaration(self, number):
        path = next((self.data / "cases/cards").glob(f"*/{number:05}-*.json"))
        row = json.loads(path.read_text(encoding="utf8"))
        return row["card"], row["recipes"][0]

    def test_response_and_destination(self):
        for number, target, own in ((10064, "Grizzly Bears", True), (12132, "Grizzly Bears", False),
                                    (8036, "Air Elemental", False), (9342, "Ornithopter", False),
                                    (7937, "Forest", False), (11740, "player", False)):
            name, decl = self.declaration(number)
            shape = recipes.spec(decl, self.oracle[name])
            for variant in decl["variants"]:
                with self.subTest(card=name, variant=variant):
                    seat = int(variant[-1])
                    case = recipes.scenario(name, number, decl, shape, variant)
                    cards = {c["ref"]: c for c in case["setup"]}
                    steps = case["steps"]
                    ops = [s["op"] for s in steps]
                    self.assertLess(ops.index("assert_spell_target_count"), ops.index("cast_response"))
                    self.assertEqual([op for op in ops if op.startswith("resolve")], ["resolve_response"])
                    self.assertEqual(cards["answer"]["player"], 1 - seat)
                    if variant.startswith("counter"):
                        self.assertEqual(cards["answer"]["name"], "Counterspell")
                    elif target == "player":
                        self.assertEqual(cards["answer"]["name"], "Gilded Light")
                    else:
                        controller = seat if own else 1 - seat
                        self.assertEqual(cards["answer"]["name"], "Boomerang")
                        self.assertEqual(cards["target"]["name"], target)
                        self.assertEqual(cards["target"]["player"], controller)
                        self.assertEqual([s["player"] for s in steps if s["op"] == "choose_target"
                                          and s["ref"] == "target"], [seat, 1 - seat])
                        self.assertIn(dict(op="assert_zone_contains", zone="hand", player=controller,
                                           value=recipes.PERMANENTS[target][0]), steps)

    def test_enchant_restrictions(self):
        for number, target, own in ((5514, "Forest", False), (12157, "player", False),
                                    (17216, "Grizzly Bears", True), (18184, "Grizzly Bears", False),
                                    (16797, "Grizzly Bears", False)):
            name, decl = self.declaration(number)
            shape = recipes.spec(decl, self.oracle[name])
            self.assertEqual((shape["target"], shape["own"]), (target, own))
        with self.assertRaises(ValueError):
            recipes.parameters(self.oracle["Spellweaver Volute"])

    def test_requires_review_after_changes(self):
        name, decl = self.declaration(10064)
        record = self.oracle[name]
        for changed in (dict(record, mana_cost="{G}"), dict(record, oracle_text="Destroy target land.")):
            with self.assertRaises(ValueError):
                recipes.spec(decl, changed)
        with self.assertRaises(ValueError):
            recipes.spec(dict(decl, variants=["counter_0"]), record)
