import hashlib
from pathlib import Path
import struct
import tempfile
import unittest

from card_coverage import coverage, implemented


class CoverageTests(unittest.TestCase):
    def test_bindings_and_coded_bitmap(self):
        names = ["Vanilla", "Placeholder", "Null", "New, Card"]
        strings = bytearray()
        data = bytearray()
        rows = []
        for cid, handler in enumerate(["card_dummy", "card_dummy", "NULL", "card_new"]):
            record = bytearray(0x98)
            struct.pack_into("<II4xI4xI", record, 0, cid, len(strings), 1, 7)
            data.extend(record)
            strings.extend(names[cid].encode() + b"\0")
            rows.append(f'  {{ 0, "{names[cid]}", {cid}, 2, -1, 4, {{ 0, 1, 0 }}, '
                        f'1, 1, 0, 0, {handler}, 0, 0, 0, 8, 0, 0, 1 }}, /* {cid}: test */')
        blob = struct.pack("<II", len(names), len(strings)) + data + strings + struct.pack("<IB", 1, 5)
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "cards.dat"
            table = Path(directory) / "carddata.c"
            database.write_bytes(blob)
            table.write_text(f"/* Cards.dat SHA256: {hashlib.sha256(blob).hexdigest()} */\n"
                             + "\n".join(rows), encoding="utf-8")
            self.assertEqual(implemented(database, table), {"vanilla", "new, card"})
            database.write_bytes(blob[:-1])
            with self.assertRaisesRegex(ValueError, "hash"):
                implemented(database, table)

    def test_reprints_faces_and_variants(self):
        card = dict(set="abc", set_name="Example", name="Front // Back", games=["paper"],
                    layout="transform", card_faces=[{"name": "Front"}, {"name": "Back"}],
                    collector_number="1", oracle_id="one")
        cards = [card, dict(card, lang="fr"), dict(card, collector_number="2"),
                 dict(card, set="def"), dict(card, layout="token", oracle_id="token"),
                 dict(card, games=["arena"], oracle_id="digital"),
                 dict(card, name="Missing", card_faces=[], oracle_id="two", collector_number="3")]
        self.assertEqual(list(coverage(cards, {"front"})),
                         [("ABC", "Example", 1, 2, 1, "50.0%"),
                          ("DEF", "Example", 1, 1, 0, "100.0%")])
        self.assertEqual(list(coverage(cards, {"front"}, True, ["ABC"])),
                         [("ABC", "Example", 2, 3, 1, "66.7%")])
