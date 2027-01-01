import json
from pathlib import Path
import unittest

import combat_keyword_removal_recipes as combat


class CombatKeywordRemovalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = Path(__file__).parent / "data"
        cls.oracle = json.loads((data / "oracle.json").read_text(encoding="utf8"))["cards"]
        cls.cards = data / "cases" / "cards"

    def declaration(self, csvid):
        path = next(self.cards.glob(f"*/{csvid:05}-*.json"))
        doc = json.loads(path.read_text())
        return doc["card"], doc["recipes"][0]

    def scenario(self, csvid, variant):
        name, declaration = self.declaration(csvid)
        shape = combat.spec(declaration, self.oracle[name])
        self.assertIn(variant, declaration["variants"])
        return combat.scenario(name, csvid, declaration, shape, variant)

    def test_removing_haste_and_defender_has_opposite_results(self):
        for csvid, allowed in ((5900, 1), (3668, 0)):
            for mode, legal in (("printed", allowed), ("frog", 1-allowed)):
                case = self.scenario(csvid, mode + "_1")
                self.assertIn(dict(op="attack", ref="source", value=legal), case["steps"])
                self.assertEqual("sick" in case["setup"][0].get("state", []), csvid == 5900)

    def test_shroud_and_hexproof_distinguish_friendly_sources(self):
        for csvid, allowed in ((1233, 0), (11994, 1)):
            for mode, legal in (("friendly", allowed), ("opposing", 0)):
                case = self.scenario(csvid, mode + "_0")
                self.assertIn(dict(op="can_target_creature", ref="probe", other="source", value=legal),
                              case["steps"])

    def test_counters_survive_base_stat_change(self):
        steps = self.scenario(9807, "frog_1")["steps"]
        self.assertIn(dict(op="assert_card", ref="source", property="minus1_counters", value=2), steps)
        self.assertIn(dict(op="assert_card", ref="source", property="in_play", value=0), steps)
        self.assertNotIn("attack", [s["op"] for s in steps])

    def test_life_gain_includes_secondary_abilities(self):
        for csvid, life in ((12605, 22), (13288, 22)):
            steps = self.scenario(csvid, "printed_0")["steps"]
            self.assertIn(dict(op="assert_life", player=0, value=life), steps)

    def test_rejects_changed_text_or_missing_controls(self):
        name, decl = self.declaration(5900)
        record = self.oracle[name]
        with self.assertRaises(ValueError):
            combat.spec(decl, dict(record, oracle_text="Haste"))
        with self.assertRaises(ValueError):
            combat.spec(dict(decl, variants=["printed_0"]), record)
