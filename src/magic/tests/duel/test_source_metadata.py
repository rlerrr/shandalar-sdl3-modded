"""Source edits must not invalidate Oracle-backed test authoring."""
import importlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from generate_cases import registry

HERE = Path(__file__).resolve().parent
MODULES = (
    'additional_damage_auras', 'attack_tap_creatures',
    'block_damage_destruction', 'borderpost_alternate_cast', 'buyback_spell',
    'cannot_attack_or_block_alone', 'conditional_blocking_legality',
    'divided_damage_spell', 'each_end_step_history_trigger',
    'pending_spell_composition', 'player_hexproof',
    'spell_or_permanent_recolor', 'staff_magus_cast_land_life',
    'targeted_self_sacrifice', 'unblockability_composition',
    'visions_typed_return_land',
)


class SourceMetadataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.oracle = json.loads((HERE / 'data/oracle.json').read_bytes())['cards']
        cls.rows = {row['name']: row for row in registry()}
        cls.modules = [importlib.import_module(name + '_recipes') for name in MODULES]

    def test_witness_validation_does_not_read_engine_source_bytes(self):
        def guard(original):
            def read(path, *args, **kwargs):
                if path.suffix in {'.c', '.cpp', '.h'}:
                    self.fail('Authoring validation read engine source: ' + str(path))
                return original(path, *args, **kwargs)
            return read

        with patch.object(Path, 'read_bytes', guard(Path.read_bytes)), \
                patch.object(Path, 'read_text', guard(Path.read_text)):
            for module in self.modules:
                with self.subTest(module=module.__name__):
                    module.validate_witnesses(self.oracle, self.rows)

    def test_oracle_and_registry_mismatches_still_fail(self):
        for module in self.modules:
            profile = getattr(module, 'profiles', getattr(module, 'profile', None))()
            name = next(iter(profile['sources']))
            with self.subTest(module=module.__name__, field='oracle_text'):
                oracle = dict(self.oracle)
                oracle[name] = dict(oracle[name], oracle_text=oracle[name]['oracle_text'] + ' ')
                with self.assertRaises(ValueError):
                    module.validate_witnesses(oracle, self.rows)
            with self.subTest(module=module.__name__, field='handler'):
                rows = dict(self.rows)
                rows[name] = dict(rows[name], handler='card_dummy')
                with self.assertRaises(ValueError):
                    module.validate_witnesses(self.oracle, rows)

    def test_profile_source_references_have_no_file_hash_locks(self):
        def check(node):
            if isinstance(node, dict):
                source = node.get('path', node.get('file', ''))
                if isinstance(source, str) and source.startswith('src/'):
                    self.assertNotIn('sha256', node)
                    self.assertNotIn('source_sha256', node)
                for child in node.values():
                    check(child)
            elif isinstance(node, list):
                for child in node:
                    check(child)

        for path in sorted((HERE / 'data').glob('*profiles.json')):
            with self.subTest(profile=path.name):
                check(json.loads(path.read_bytes()))


if __name__ == '__main__':
    unittest.main()
