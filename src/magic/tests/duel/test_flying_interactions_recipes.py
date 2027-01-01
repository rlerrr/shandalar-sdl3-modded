import json
from pathlib import Path
import unittest

import flying_interactions_recipes as flying


class FlyingInteractionsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = Path(__file__).parent / "data"
        cls.oracle = json.loads((data / "oracle.json").read_text(encoding="utf8"))["cards"]
        path = data / "cases/cards/009/00981-blinding-angel.json"
        cls.declaration = json.loads(path.read_text())["recipes"][0]
        cls.record = cls.oracle["Blinding Angel"]
        shape = flying.spec(cls.declaration, cls.record)
        cls.cases = {v: flying.scenario("Blinding Angel", 981, cls.declaration, shape, v)
                     for v in flying.variants(shape)}

    def test_block_attempts_preserve_legal_assignment(self):
        for owner in (0, 1):
            case = self.cases[f"block_{owner}"]
            self.assertEqual(case["steps"][0], dict(op="turn", player=1-owner))
            attempts = [(s["ref"], s["other"], s["value"]) for s in case["steps"] if s["op"] == "block"]
            self.assertEqual(attempts, [("bear", "drake", 0), ("source", "warrior", 0), ("source", "drake", 1)])

    def test_shift_and_removal_restore_both_sides(self):
        for owner in (0, 1):
            steps = self.cases[f"shift_{owner}"]["steps"]
            for ref, powers in {"source": [2, 4, 2], "drake": [2, 4, 2], "bear": [2, 0, 2]}.items():
                self.assertEqual([s["value"] for s in steps if s.get("ref") == ref
                                  and s.get("property") == "power"], powers)

    def test_requires_printed_flying_and_reviewed_text(self):
        for text in ("{U}: This creature gains flying until end of turn.", "Flying\nHaste"):
            with self.assertRaises(ValueError):
                flying.spec(self.declaration, dict(self.record, oracle_text=text))
        with self.assertRaises(ValueError):
            flying.spec(dict(self.declaration, variants=["block_0"]), self.record)

    def test_witness_changes_require_review(self):
        changed = dict(self.oracle, Naturalize=dict(self.oracle["Naturalize"], mana_cost="{G}"))
        with self.assertRaises(ValueError):
            flying.validate_witnesses(changed, flying.WITNESSES)
