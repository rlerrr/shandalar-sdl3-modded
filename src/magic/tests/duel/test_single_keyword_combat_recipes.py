import json
from pathlib import Path
import unittest

import single_keyword_combat_recipes as combat


class KeywordCombatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = Path(__file__).parent / "data"
        cls.oracle = json.loads((data / "oracle.json").read_text(encoding="utf8"))["cards"]
        cls.cards = data / "cases" / "cards"

    def cases(self, csvid):
        path = next(self.cards.glob(f"*/{csvid:05}-*.json"))
        doc = json.loads(path.read_text(encoding="utf8"))
        decl = doc["recipes"][0]
        record = self.oracle[doc["card"]]
        shape = combat.spec(decl, record)
        cases = combat.expand(doc["card"], csvid, decl, shape, decl["variants"], {}, self.oracle)
        return {case["_recipe"]["variant"]: case for case in cases}

    def test_landwalk_changes_only_defending_land(self):
        cases = self.cases(3709)
        for seat in (0, 1):
            for mode, land, allowed in (("matching_land", "Swamp", 0), ("different_land", "Forest", 1)):
                case = cases[f"{mode}_{seat}"]
                terrain = next(c for c in case["setup"] if c["ref"] == "terrain")
                self.assertEqual((terrain["player"], terrain["name"]), (1 - seat, land))
                self.assertIn(dict(op="block", ref="blocker", other="source", value=allowed), case["steps"])

    def test_small_trampler_has_excess_damage(self):
        steps = self.cases(13676)["blocked_0"]["steps"]
        self.assertIn(dict(op="cast", ref="growth", value=1), steps)
        self.assertIn(dict(op="assert_life", player=1, value=17), steps)

    def test_double_strike_deals_both_hits_only_when_unblocked(self):
        cases = self.cases(7781)
        for mode, life in (("blocked", 20), ("unblocked", 18)):
            self.assertIn(dict(op="assert_life", player=0, value=life), cases[f"{mode}_1"]["steps"])

    def test_declared_matchups_and_oracle_must_stay_in_sync(self):
        path = self.cards / "037" / "03709-bog-raiders.json"
        decl = json.loads(path.read_text(encoding="utf8"))["recipes"][0]
        record = self.oracle["Bog Raiders"]
        with self.assertRaises(ValueError):
            combat.spec(dict(decl, variants=decl["variants"][:-1]), record)
        for change in (dict(power="9"), dict(oracle_text="Forestwalk"), dict(mana_cost="{B}")):
            with self.assertRaises(ValueError):
                combat.spec(decl, dict(record, **change))
