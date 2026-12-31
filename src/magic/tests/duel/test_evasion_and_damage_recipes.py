import json
from pathlib import Path
import unittest

import evasion_and_damage_recipes as combat


class EvasionAndDamageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = Path(__file__).parent / "data"
        cls.oracle = json.loads((data / "oracle.json").read_text(encoding="utf8"))["cards"]
        cls.cards = data / "cases" / "cards"

    def declaration(self, csvid):
        path = next(self.cards.glob(f"*/{csvid:05}-*.json"))
        doc = json.loads(path.read_text(encoding="utf8"))
        return doc["card"], doc["recipes"][0]

    def steps(self, csvid, variant):
        name, decl = self.declaration(csvid)
        shape = combat.spec(decl, self.oracle[name])
        self.assertIn(variant, decl["variants"])
        return combat.combat_case(name, csvid, decl, shape, variant, self.oracle)["steps"]

    def test_protection_overrides_reach(self):
        for mode, allowed in (("reach", 0), ("protected_color", 0), ("flyer", 1)):
            self.assertIn(dict(op="block", ref="blocker", other="source", value=allowed),
                          self.steps(6495, mode + "_1"))
        for mode in ("ground", "reach"):
            self.assertIn(dict(op="can_target_creature", ref="blocker", other="source", value=0),
                          self.steps(6495, mode + "_0"))

    def test_infect_distinguishes_player_and_creature_damage(self):
        self.assertIn(dict(op="assert_poison", player=1, value=1), self.steps(11608, "open_0"))
        blocked = self.steps(11608, "reach_0")
        self.assertIn(dict(op="assert_poison", player=1, value=0), blocked)
        self.assertIn(dict(op="assert_card", ref="blocker", property="minus1_counters", value=1), blocked)

    def test_shroud_rejects_both_players(self):
        steps = self.steps(1682, "flyer_1")
        for ref in ("friendly", "blocker"):
            self.assertIn(dict(op="can_target_creature", ref=ref, other="source", value=0), steps)

    def test_trample_and_double_strike(self):
        self.assertIn(dict(op="assert_life", player=1, value=18), self.steps(12932, "flyer_0"))
        self.assertIn(dict(op="assert_life", player=0, value=16), self.steps(13978, "ground_1"))
        self.assertIn(dict(op="assert_card", ref="blocker", property="in_play", value=0),
                      self.steps(13978, "reach_0"))

    def test_oracle_and_matchup_changes_require_review(self):
        name, decl = self.declaration(514)
        record = self.oracle[name]
        with self.assertRaises(ValueError):
            combat.spec(decl, dict(record, oracle_text="Flying, haste"))
        with self.assertRaises(ValueError):
            combat.spec(dict(decl, variants=decl["variants"][:-1]), record)
