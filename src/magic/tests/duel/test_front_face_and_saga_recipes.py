import json
from pathlib import Path
import unittest

import front_face_zones_recipes as fronts
import saga_first_chapter_recipes as sagas
from run_cases import with_crash_code


class FaceAndChapterTests(unittest.TestCase):
    data = Path(__file__).parent / "data"

    @classmethod
    def setUpClass(cls):
        cls.oracle = json.loads((cls.data / "oracle.json").read_text(encoding="utf8"))["cards"]

    def declaration(self, number):
        path = next((self.data / "cases/cards").glob(f"*/{number:05}-*.json"))
        return json.loads(path.read_text(encoding="utf8"))["recipes"][0]

    def test_front_face_only(self):
        for number, name, counter in ((7175, "Bushi Tenderfoot", "exclude"),
                                      (11887, "Bloodline Keeper", "exclude"),
                                      (12147, "Chalice of Life", "annul")):
            face = self.oracle[name]["card_faces"][0]
            shape = fronts.spec(self.declaration(number), self.oracle[name])
            self.assertEqual(shape["mana_cost"], face["mana_cost"])
            self.assertEqual(shape["counter"], counter)
        with self.assertRaises(ValueError):
            fronts.parameters(self.oracle["Archdemon of Greed"])

    def test_saga_entry(self):
        for name, number in (("Chainer's Torment", 18369), ("Song of Freyalise", 18510)):
            decl = self.declaration(number)
            shape = sagas.spec(decl, self.oracle[name])
            for seat in (0, 1):
                steps = sagas.scenario(name, number, decl, shape, f"entry_{seat}", {})["steps"]
                self.assertIn(dict(op="assert_counter", ref="source", counter_kind="lore", value=1), steps)
                if number == 18369:
                    self.assertIn(dict(op="assert_life", player=seat, value=22), steps)
                    self.assertIn(dict(op="assert_life", player=1 - seat, value=18), steps)
                else:
                    self.assertIn(dict(op="assert_mana", player=seat, color=3, value=1), steps)
                    self.assertIn(dict(op="assert_card", ref="witness", property="tapped", value=1), steps)

    def test_crash_signature(self):
        for code in (3221225725, -1073741571):
            self.assertIn("DUEL_PROCESS_EXIT: 0xc00000fd", with_crash_code("", "crash", code))
        self.assertEqual(with_crash_code("failure", "assertion", 1), "failure")
        self.assertEqual(with_crash_code("timeout", "timeout", None), "timeout")
