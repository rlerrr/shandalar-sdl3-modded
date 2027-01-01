import json
from pathlib import Path
import unittest

import uncounterable_spells_recipes as spells


class UncounterableTests(unittest.TestCase):
    data = Path(__file__).parent / "data"

    @classmethod
    def setUpClass(cls):
        cls.oracle = json.loads((cls.data / "oracle.json").read_text(encoding="utf8"))["cards"]

    def case(self, number, variant):
        path = next((self.data / "cases/cards").glob(f"*/{number:05}-*.json"))
        row = json.loads(path.read_text(encoding="utf8"))
        name, decl = row["card"], row["recipes"][0]
        shape = spells.spec(decl, self.oracle[name])
        self.assertIn(variant, decl["variants"])
        rows = {"Grizzly Bears": {"csvid": 106}, name: {"csvid": number}}
        return spells.scenario(name, number, decl, shape, variant, rows)

    def test_failed_counter_still_draws(self):
        for mode in ("remand", "exclude", "dissipate", "lapse"):
            steps = self.case(12768, mode + "_1")["steps"]
            zone = "hand" if mode in ("remand", "exclude") else "library"
            self.assertIn(dict(op="assert_zone_contains", player=0, zone=zone, value=126), steps)
            self.assertIn(dict(op="assert_card", ref="spell", property="in_play", value=1), steps)

    def test_global_protection(self):
        for number in (1043, 8081):
            case = self.case(number, "opposing_0")
            self.assertEqual(case["setup"][2]["player"], 1)
            self.assertIn(dict(op="assert_card", ref="spell", property="in_play", value=1), case["steps"])
            steps = self.case(number, "removed_0")["steps"]
            self.assertIn(dict(op="assert_zone_contains", player=0, zone="graveyard", value=106), steps)

    def test_burn_targets_opponent(self):
        steps = self.case(19398, "remand_0")["steps"]
        self.assertIn(dict(op="choose_player", player=0, value=1), steps)
        self.assertIn(dict(op="assert_life", player=1, value=14), steps)
