"""Checks for PE card-table ordering and narrowly scoped recovered-pointer repairs."""
import copy
import json
from pathlib import Path
import struct
import unittest

from import_carddata_exe import extract, correct_bindings, bind_null_handler, load_null_handlers


class CardDataExeTests(unittest.TestCase):
    def test_null_additions_require_original_identity_and_null_binding(self):
        row = dict(csvid=5465, iid=11452, address=0)
        additions = {'5465': dict(name='Afflict', source_iid=11452,
                                 handler='manalinkeh_card_afflict')}
        self.assertEqual(bind_null_handler(row, 'Afflict', 'NULL', additions),
                         'manalinkeh_card_afflict')
        self.assertEqual(bind_null_handler(dict(csvid=12), 'Bayou', 'land', additions), 'land')
        for changed, name, handler in [(dict(row, address=1), 'Afflict', 'NULL'),
                                        (dict(row, iid=1), 'Afflict', 'NULL'),
                                        (row, 'Other', 'NULL'), (row, 'Afflict', 'card_dummy')]:
            with self.subTest(row=changed, name=name, handler=handler):
                with self.assertRaisesRegex(ValueError, 'Stale null-handler'):
                    bind_null_handler(changed, name, handler, additions)

    def test_null_addition_manifest_is_valid_and_matches_generated_registry(self):
        root = Path(__file__).resolve().parents[1]
        additions = load_null_handlers(root / 'tools/carddata_null_handlers.json')
        registry = (root / 'src/magic/src/carddata.c').read_text()
        for key, record in additions.items():
            with self.subTest(card=record['name']):
                row = next(line for line in registry.splitlines()
                           if f'/* {record["source_iid"]}: {record["name"]} */' in line)
                self.assertIn(f', {key},', row)
                self.assertIn(f', {record["handler"]},', row)
                if record.get('cycling'):
                    # cc[2] is the hand-ability category, not a mana cost.
                    self.assertRegex(row, r'\{ \d+, \d+, 4 \}')
                if record.get('madness'):
                    self.assertRegex(row, r'\{ \d+, \d+, 11 \}')
                if record.get('modify_cost'):
                    self.assertRegex(row, r'\}, -?\d+, -?\d+, 1, \d+, manalinkeh_')
                if record.get('force_attack'):
                    self.assertIn('0x01000000u', row)
                if record.get('play_cost'):
                    self.assertIn('0x40000000u', row)

    def test_null_handler_discovery_metadata_requires_explicit_true(self):
        record = dict(name='Card', reason='Reviewed addition', source_iid=1,
                      handler='manalinkeh_card_example')
        class Manifest:
            def read_text(self):
                return json.dumps({'version': 1, 'cards': {'1': record}})
        for field in ('cycling', 'madness', 'modify_cost', 'force_attack', 'play_cost'):
            record[field] = True
            self.assertTrue(load_null_handlers(Manifest())['1'][field])
            for value in (False, 0, 1, 'true'):
                record[field] = value
                with self.subTest(field=field, value=value):
                    with self.assertRaisesRegex(ValueError, 'Invalid null-handler'):
                        load_null_handlers(Manifest())
            del record[field]

    def test_null_handler_hand_categories_are_mutually_exclusive(self):
        record = dict(name='Card', reason='Reviewed addition', source_iid=1,
                      handler='manalinkeh_card_example', cycling=True, madness=True)
        class Manifest:
            def read_text(self):
                return json.dumps({'version': 1, 'cards': {'1': record}})
        with self.assertRaisesRegex(ValueError, 'Invalid null-handler'):
            load_null_handlers(Manifest())

    def image(self):
        records = []
        for name, csvid, address in [('First', 42, 0), ('Second', 11, 0x2010000)] + [('Dummy', -1, 0)] * 16:
            row = bytearray(72)
            row[0] = 255 if csvid == -1 else 0
            row[1:1 + len(name)] = name.encode()
            struct.pack_into('<i', row, 36, csvid)
            struct.pack_into('<I', row, 52, address)
            records.append(bytes(row))
        section = b'*' * 16 + b''.join(records) + bytes(72)
        image = bytearray(512)
        image[:2] = b'MZ'
        struct.pack_into('<I', image, 0x3c, 0x80)
        image[0x80:0x84] = b'PE\0\0'
        struct.pack_into('<HH', image, 0x84, 0x14c, 1)
        struct.pack_into('<H', image, 0x94, 0xe0)
        struct.pack_into('<H', image, 0x98, 0x10b)
        image[0x178:0x180] = b'.cards\0\0'
        struct.pack_into('<4I', image, 0x180, len(section), 0x1000, len(section), 512)
        return bytes(image) + section, records

    def test_original_iids_and_null_handlers_are_preserved(self):
        image, expected = self.image()
        class Image:
            def read_bytes(self): return image
        original, records = extract(Image())
        self.assertEqual(original, image)
        self.assertEqual([r['raw'] for r in records], expected)
        self.assertEqual([(r['iid'], r['csvid'], r['address']) for r in records[:2]],
                         [(0, 42, 0), (1, 11, 0x2010000)])
        self.assertEqual(Image().read_bytes(), image)

    def test_missing_dynamic_slots_rejected(self):
        image, _ = self.image()
        image = bytearray(image)
        struct.pack_into('<i', image, 512 + 16 + 17 * 72 + 36, 999)
        class Image:
            def read_bytes(self): return image
        with self.assertRaisesRegex(ValueError, 'dynamic slots'):
            extract(Image())

    def test_reviewed_correction_preserves_raw_pointer(self):
        row = dict(iid=21922, csvid=21990, name='Skyclave Basilica', address=0x42012f4a)
        correction = dict(version=1, source_sha256='expected', cards={'21990': dict(
            name=row['name'], source_iid=row['iid'], source_address='0x42012f4a',
            corrected_address='0x02012f4a', handler='land')})
        self.assertEqual(correct_bindings([row], 'expected', correction, {0x2012f4a: 'land'}), [21990])
        self.assertEqual(row['address'], 0x42012f4a)
        self.assertEqual(row['effective_address'], 0x2012f4a)
        for key, value in [('name', 'Another card'), ('source_iid', 1), ('source_address', '0x1234')]:
            stale = copy.deepcopy(correction)
            stale['cards']['21990'][key] = value
            with self.assertRaisesRegex(ValueError, 'Stale binding'):
                correct_bindings([row], 'expected', stale, {0x2012f4a: 'land'})
        with self.assertRaisesRegex(ValueError, 'source executable'):
            correct_bindings([row], 'different', correction, {0x2012f4a: 'land'})
        with self.assertRaisesRegex(ValueError, 'corrected handler'):
            correct_bindings([row], 'expected', correction, {0x2012f4a: 'other'})


if __name__ == '__main__':
    unittest.main()
