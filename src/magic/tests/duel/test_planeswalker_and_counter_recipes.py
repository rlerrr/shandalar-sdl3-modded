import json
from pathlib import Path
import unittest

import conditional_stats_control_recipes as conditional
import creature_counter_destinations_recipes as creatures
import creature_exile_power_recipes as exile
import planeswalker_entry_damage_recipes as walkers
import noncreature_counter_destinations_recipes as spells


class PermanentAndSpellTests(unittest.TestCase):
    data = Path(__file__).parent / "data"

    @classmethod
    def setUpClass(cls):
        cls.oracle = json.loads((cls.data / "oracle.json").read_text(encoding="utf8"))["cards"]

    def build(self, module, number, variant):
        path = next((self.data / "cases/cards").glob(f"*/{number:05}-*.json"))
        row = json.loads(path.read_text(encoding="utf8"))
        name, decl = row["card"], row["recipes"][0]
        shape = module.spec(decl, self.oracle[name])
        self.assertIn(variant, decl["variants"])
        return module.scenario(name, number, decl, shape, variant)

    def test_loyalty_damage_and_death(self):
        for number, start in ((13741, 2), (10780, 3), (10933, 6)):
            for seat in (0, 1):
                for mode, damage in (("bolt", 3), ("shock", 2)):
                    steps = self.build(walkers, number, f"{mode}_{seat}")["steps"]
                    counters = [s["value"] for s in steps if s["op"] == "assert_counter"]
                    if start > damage:
                        self.assertEqual(counters, [start, start - damage])
                    else:
                        self.assertEqual(counters, [start])
                        self.assertIn(dict(op="assert_zone_contains", player=seat, zone="graveyard",
                                           value=number), steps)

    def test_bounce_and_destroy(self):
        for mode, zone in (("bounce", "hand"), ("destroy", "graveyard")):
            steps = self.build(walkers, 10933, mode + "_1")["steps"]
            self.assertIn(dict(op="assert_zone_contains", player=1, zone=zone, value=10933), steps)

    def test_typed_counters(self):
        for number, mode, answer in ((18, "annul", "Annul"), (9665, "negate", "Negate")):
            case = self.build(spells, number, mode + "_0")
            self.assertEqual(case["setup"][1]["name"], answer)
            self.assertIn(dict(op="assert_zone_contains", player=0, zone="graveyard", value=number),
                          case["steps"])
            self.assertEqual(any(s["op"] == "assert_spell_target_count" for s in case["steps"]),
                             mode == "negate")

    def test_last_known_power(self):
        for seat in (0, 1):
            for mode, life in (("bounce", 20), ("exile", 22), ("boost", 25), ("interrupt", 22)):
                case = self.build(exile, 3179, f"{mode}_{seat}")
                steps = case["steps"]
                self.assertIn(dict(op="assert_life", player=seat, value=life), steps)
                self.assertIn(dict(op="assert_zone_contains", player=seat, value=3179,
                                   zone="hand" if mode == "bounce" else "exile"), steps)
                if mode in ("boost", "interrupt"):
                    self.assertIn(dict(op="cast_response", value=1,
                                       ref="pump" if mode == "boost" else "removal"), steps)

    def test_no_trigger_after_exile(self):
        steps = self.build(exile, 18405, "boost_0")["steps"]
        self.assertIn(dict(op="assert_life", player=0, value=27), steps)
        self.assertIn(dict(op="assert_card", ref="witness", property="damage", value=0), steps)

    def test_devotion_only_changes_permanent_type(self):
        for seat in (0, 1):
            steps = self.build(creatures, 13833, f"exclude_{seat}")["steps"]
            self.assertIn(dict(op="can_cast_response", ref="noncreature", value=0), steps)
            self.assertIn(dict(op="can_cast_response", ref="answer", value=1), steps)
            self.assertIn(dict(op="cast_response", ref="answer", value=1), steps)

    def test_conditional_bonus_requires_control(self):
        path = next((self.data / "cases/cards").glob("*/17453-*.json"))
        decl = json.loads(path.read_text(encoding="utf8"))["recipes"][0]
        name = "Kumena's Speaker"
        shape = conditional.spec(decl, self.oracle[name])
        rows = {"Island": {"csvid": 126}, "Merfolk of the Pearl Trident": {"csvid": 160}}
        self.assertEqual(len(decl["variants"]), 8)
        for variant in decl["variants"]:
            index, side, seat = variant.split("_")
            case = conditional.scenario(name, 17453, decl, shape, variant, rows)
            support = case["setup"][1]
            self.assertEqual(support["name"], list(rows)[int(index)])
            self.assertEqual(support["player"], int(seat) if side == "own" else 1 - int(seat))
            for prop in ("power", "toughness"):
                values = [s["value"] for s in case["steps"] if s.get("property") == prop]
                self.assertEqual(values, [2 if side == "own" else 1, 1])

    def test_unsupported_records(self):
        for name in ("Primeval Titan", "Lightning Bolt"):
            with self.assertRaises(ValueError):
                spells.parameters(self.oracle[name])
        with self.assertRaises(ValueError):
            walkers.parameters(dict(self.oracle["Gideon Jura"], loyalty="X"))
