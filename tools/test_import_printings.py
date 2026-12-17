import struct
import unittest

from import_printings import build, pack_printings, ordered_printings


def printing(uid, date="2000-01-01", **fields):
    return dict(dict(id=uid, released_at=date, lang="en", layout="normal",
                     name="Island", set="test", set_name="Test", collector_number="1",
                     artist="Example", rarity="common", frame="1997", border_color="black",
                     image_uris={"art_crop": "https://cards.scryfall.io/art_crop/test.jpg"}),
                **fields)


class PrintingTests(unittest.TestCase):
    def test_packed_index(self):
        uid = "01234567-89ab-cdef-0123-456789abcdef"
        url = f"https://cards.scryfall.io/art_crop/back/0/1/{uid}.jpg?4000000000"
        card = printing(uid, artist="Ren\u00e9e", image_uris={"art_crop": url})
        catalog, _ = build({"910": "Island"}, [card], {"910": ["old", uid]}, {})
        packed = pack_printings(catalog, {"test": 8}, [42])
        self.assertEqual(struct.unpack_from("<4sIHH", packed), (b"PRN1", 1, 1, 2))
        self.assertEqual(struct.unpack_from("<HHHHB16sI", packed, 12),
                         (910, 2 | 1024 | 2048, 0, 1, 8,
                          bytes.fromhex(uid.replace("-", "")), 4000000000))
        self.assertEqual(packed[41:], b"*\0" + "Ren\u00e9e\0Test\0".encode())
        catalog["910"]["printings"][2]["art_crop"] = url.replace("/0/", "/a/")
        with self.assertRaises(ValueError):
            pack_printings(catalog, {}, [])

    def test_token_namespace_and_old_slot(self):
        registry = {"910": ["creature"]}
        cards = [printing("creature", name="Assembly-Worker"),
                 printing("worker", name="Assembly-Worker", layout="token"),
                 printing("bear", name="Bear", layout="token")]
        catalog, report = build({"910": "Assembly-Worker", "2": "Bear", "3": "Assembly-Worker"},
                                cards, registry, {}, {"910": (4096, 8), "2": (4096, 8)})
        self.assertEqual(registry["910"], ["creature", "worker"])
        self.assertEqual(list(catalog["910"]["printings"]), [2])
        self.assertEqual(catalog["3"]["printings"][1]["id"], "creature")
        self.assertEqual(report["alternates"]["2"][1], "token")

    def test_forms_and_special_cards(self):
        names = {"1": "Mutavault Animated", "2": "Mutavault", "3": "Fire // Ice",
                 "4": "Leering Emblem", "5": "Apex", "6": "Half", "7": "Unknown"}
        cards = [printing("land", name="Mutavault"),
                 printing("both", name="Fire // Ice", layout="split",
                          card_faces=[{"name": "Fire"}, {"name": "Ice"}]),
                 printing("gear", name="Leering Emblem"),
                 printing("mutate", layout="mutate", name="Apex"),
                 printing("saw", name="Smelt // Herd // Saw", layout="split")]
        catalog, report = build(names, cards, {}, {}, {"1": (0, 7), "6": (4096, 8)})
        self.assertEqual(catalog["1"], catalog["2"])
        self.assertEqual(catalog["3"]["printings"][1]["id"], "both")
        self.assertEqual(report["alternates"]["6"][1], "source")
        self.assertEqual(report["unmatched"], {"7": "Unknown"})
        self.assertEqual(len(catalog), 6)

    def test_disabled_and_unavailable(self):
        names = {"1": "** AVATAR - Akroma", "2": "Scheme title", "3": "Empty",
                 "4": "Blinding Radiance", "5": "Avatar of Woe"}
        catalog, report = build(names, [printing("card", name="Avatar of Woe")], {}, {},
                                {"2": (4096, 10), "3": (0, 0)})
        self.assertEqual(set(report["excluded"]), {"1", "2", "3"})
        self.assertEqual(report["unavailable"], {"4": "Blinding Radiance"})
        self.assertEqual(list(catalog), ["5"])

    def test_frozen_keeps_registry_unchanged(self):
        registry = {"1": ["old"]}
        catalog, _ = build({"1": "Island"}, [printing("new"), printing("old")],
                           registry, {}, frozen=True)
        self.assertEqual(registry["1"], ["old"])
        self.assertEqual(catalog["1"]["printings"][1]["id"], "old")

    def test_regular_printing_precedes_stamped_promo(self):
        cards = [printing("promo", "2015-09-26", promo=True),
                 printing("regular", "2015-10-02", set_name="Battle for Zendikar")]
        registry = {"15433": ["promo", "regular"]}
        catalog, _ = build({"15433": "Island"}, cards, registry, {})
        self.assertEqual(catalog["15433"]["main"], 2)
        self.assertEqual(registry["15433"], ["promo", "regular"])
        cid, slot, main, record = next(ordered_printings(catalog))
        self.assertEqual((cid, slot, main, record["set_name"]), ("15433", 2, True, "Battle for Zendikar"))
        forced, _ = build({"15433": "Island"}, cards, registry, {"main": {"15433": "promo"}})
        self.assertEqual(forced["15433"]["main"], 1)

    def test_append_only(self):
        registry = {}
        names = {"7": "Island"}
        build(names, [printing("a"), printing("b")], registry, {})
        cards = [printing("b"), printing("c", "1999-01-01")]
        catalog, _ = build(names, cards, registry, {})
        self.assertEqual(registry["7"], ["a", "b", "c"])
        self.assertEqual(catalog["7"]["main"], 3)
        self.assertEqual(set(catalog["7"]["printings"]), {2, 3})
        catalog, _ = build(names, cards, registry, {"main": {"7": "b"}})
        self.assertEqual(catalog["7"]["main"], 2)
        self.assertEqual([slot for _, slot, _, _ in ordered_printings(catalog)], [2, 3])

    def test_reprint_order(self):
        cards = [printing("later", "2001-04-11", set="7ed", set_name="Seventh Edition"),
                 printing("early", "1993-08-05", set="lea")]
        catalog, _ = build({"1": "Island"}, cards, {"1": ["later"]},
                           {"sets": {"lea": "Limited Edition Alpha"}})
        self.assertEqual([(slot, r["set_name"]) for _, slot, _, r in ordered_printings(catalog)],
                         [(2, "Limited Edition Alpha"), (1, "Seventh Edition")])

    def test_fallbacks(self):
        cards = [printing("a", layout="vanguard"), printing("b", lang="fr"),
                 printing("c", artist=None), printing("d", name="Forest")]
        catalog, report = build({"1": "Island", "2": "Forest"}, cards, {}, {"exclude": ["2"]})
        self.assertFalse(catalog)
        self.assertEqual(report["excluded"], {"2": "Forest"})
        self.assertEqual(report["unmatched"], {"1": "Island"})

    def test_face_credit(self):
        face = dict(name="Back", artist="Other", image_uris={
            "art_crop": "https://cards.scryfall.io/art_crop/back.jpg"})
        card = printing("a", layout="transform", card_faces=[face])
        catalog, _ = build({"1": "Back"}, [card], {}, {})
        self.assertEqual(catalog["1"]["printings"][1]["artist"], "Other")
        self.assertEqual(catalog["1"]["printings"][1]["art_crop"],
                         "https://cards.scryfall.io/art_crop/back.jpg")

    def test_overflow(self):
        with self.assertRaisesRegex(ValueError, "1024"):
            build({"1": "Island"}, (printing(str(i)) for i in range(1024)), {}, {})


if __name__ == "__main__":
    unittest.main()
