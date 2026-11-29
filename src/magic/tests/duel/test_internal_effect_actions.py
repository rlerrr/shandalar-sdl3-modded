"""Internal-effect bindings and additive counter-alias schema transport."""
from contextlib import closing, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = next(p for p in Path(__file__).resolve().parents
            if (p / 'src/magic/tests/duel/generate_cases.py').is_file())
DUEL = ROOT / 'src/magic/tests/duel'
sys.path.insert(0, str(DUEL))
import generate_cases as gen
from case_archive import CaseArchiveReader, CaseArchiveWriter

EMBLEM = 11290
NEW_COUNTERS = {'javelin', 'blaze', 'pain'}
OLD_COUNTERS = {'plus1', 'minus1', 'charge', 'loyalty', 'knowledge', 'elixir',
                'divinity', 'quest', 'blood', 'gold', 'study', 'growth', 'ki',
                'lore', 'age', 'fade', 'time', 'depletion', 'storage', 'velocity'}


def binding(**changes):
    return dict(op='bind_internal_effect', ref='emblem', player=0, value=EMBLEM) | changes


def counter(**changes):
    return dict(op='assert_counter', ref='provider', counter_kind='pain', value=0) | changes


class InternalEffectActionTests(unittest.TestCase):
    def compile(self, steps):
        temp = tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        data, output = root / 'data', root / 'generated'
        path = data / 'cases/cards/001/provider.json'
        path.parent.mkdir(parents=True)
        oracle = json.loads((DUEL / 'data/oracle.json').read_bytes())

        def write(name, value):
            (data / name).write_text(json.dumps(value), encoding='utf8')

        write('oracle.json', dict(version=1, source=oracle['source'],
                                 cards={'Grizzly Bears': oracle['cards']['Grizzly Bears']}))
        write('oracle_aliases.json', dict(version=1, aliases={}, custom_cards={}))
        write('fixtures.json', dict(version=1, fixtures=dict(empty_main=dict(cards=[], mana=[[0]*6, [0]*6]))))
        write('unimplemented.json', dict(version=1, cases={}))
        path.write_text(json.dumps(dict(version=1, card='Grizzly Bears', csvid=106, cases=[
            dict(name='InternalEffectGenerated', fixture='empty_main', seed=123,
                 setup=[dict(name='Grizzly Bears', ref='provider', player=0, zone='battlefield')],
                 steps=steps)])), encoding='utf8')
        # The actual generator/writer still run. Close its temporary archive on
        # expected validation failures so these negative fixtures leak no handles.
        writers = []

        def writer(*args, **kwargs):
            archive = CaseArchiveWriter(*args, **kwargs)
            writers.append(archive)
            return archive

        try:
            with patch.object(gen, 'CaseArchiveWriter', side_effect=writer), redirect_stdout(StringIO()):
                gen.build(data, output, csvids=[106])
        finally:
            for archive in writers:
                if not archive.file.closed:
                    archive.file.close()
        return output

    def test_binding_valid_actors_and_registered_native_identity(self):
        self.assertIn('bind_internal_effect', gen.OPS)
        native = next(row for row in gen.registry() if row['csvid'] == EMBLEM)
        self.assertEqual((native['kind'], native['handler']), ('internal', 'manalinkeh_card_koth_emblem'))
        for player in (0, 1):
            step = binding(player=player)
            original = dict(step)
            gen.validate_internal_effect_binding(step, {EMBLEM})
            self.assertEqual(step, original)

    def test_binding_missing_and_extra_fields_are_rejected(self):
        good = binding()
        for missing in good:
            with self.subTest(missing=missing), self.assertRaises(ValueError):
                gen.validate_internal_effect_binding({k:v for k,v in good.items() if k != missing}, {EMBLEM})
        for field in ('other', 'index', 'zone', 'property', 'owner', 'color'):
            with self.subTest(extra=field), self.assertRaises(ValueError):
                gen.validate_internal_effect_binding(good | {field:0}, {EMBLEM})

    def test_binding_ref_actor_and_identity_types_are_strict(self):
        invalid = [('ref', value) for value in ('', None, False, 0, [])]
        invalid += [('player', value) for value in (-1, 2, True, False, 0.0, 1.0, '0', None)]
        invalid += [('value', value) for value in (-1, 999999999, True, False, 11290.0, '11290', None)]
        for field, value in invalid:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                gen.validate_internal_effect_binding(binding(**{field:value}), {EMBLEM, 0, 1})

    def test_generated_archive_introduces_and_uses_both_bound_refs(self):
        steps = [binding(), dict(op='can_activate', ref='emblem', value=1),
                 dict(op='activate', ref='emblem', value=1),
                 binding(ref='opposing_emblem', player=1),
                 dict(op='can_activate', ref='opposing_emblem', value=0)]
        with patch.object(gen, 'validate_internal_effect_binding', wraps=gen.validate_internal_effect_binding) as validate:
            output = self.compile(steps)
        self.assertEqual(validate.call_count, 2)
        with closing(CaseArchiveReader(output / 'duel_cases.bin')) as archive:
            header, cards, decoded = archive.load(0)
        self.assertEqual(header[0], 'InternalEffectGenerated')
        self.assertEqual(cards, [('provider', 0, 1, 106, 0)])
        self.assertEqual(decoded, [
            ('bind_internal_effect', 'emblem', '', '', 0, EMBLEM, 0, 0, 0),
            ('can_activate', 'emblem', '', '', 0, 1, 0, 0, 0),
            ('activate', 'emblem', '', '', 0, 1, 0, 0, 0),
            ('bind_internal_effect', 'opposing_emblem', '', '', 1, EMBLEM, 0, 0, 0),
            ('can_activate', 'opposing_emblem', '', '', 0, 0, 0, 0, 0)])
        manifest = json.loads((output / 'manifest.json').read_bytes())['cases']
        self.assertEqual(len(manifest), 1)

    def test_use_before_binding_is_not_silently_predeclared(self):
        with self.assertRaisesRegex(ValueError, 'Invalid action in InternalEffectGenerated'):
            self.compile([dict(op='activate', ref='emblem', value=1), binding()])

    def test_generator_rejects_binding_at_the_intended_validator(self):
        for step in (binding(player=True), binding(value=999999999), binding(index=0),
                     {k:v for k,v in binding().items() if k != 'player'}):
            with self.subTest(step=step):
                with patch.object(gen, 'validate_internal_effect_binding', wraps=gen.validate_internal_effect_binding) as validate:
                    with self.assertRaisesRegex(ValueError, 'internal effect binding requires'):
                        self.compile([step])
                self.assertEqual(validate.call_count, 1)
                self.assertEqual(validate.call_args.args[0], step)

    def test_new_and_original_counter_aliases_validate_and_transport(self):
        self.assertTrue(OLD_COUNTERS | NEW_COUNTERS <= gen.COUNTER_KINDS)
        for kind in OLD_COUNTERS | NEW_COUNTERS:
            for value in (0, 2147483647):
                gen.validate_counter_observation(counter(counter_kind=kind, value=value))
        kinds = ['loyalty', 'plus1', 'minus1', 'javelin', 'blaze', 'pain']
        steps = [counter(counter_kind=kind, value=i) for i,kind in enumerate(kinds)]
        output = self.compile(steps)
        with closing(CaseArchiveReader(output / 'duel_cases.bin')) as archive:
            decoded = archive.load(0)[2]
        self.assertEqual(decoded, [('assert_counter', 'provider', '', kind, 0, i, 0, 0, 0)
                                   for i,kind in enumerate(kinds)])

    def test_counter_rejections_keep_strict_kind_count_and_field_rules(self):
        invalid = [counter(counter_kind=kind) for kind in ('Javelin', 'unknown', '', None, True)]
        invalid += [counter(value=value) for value in (-1, 2147483648, True, False, 0.0, '0', None)]
        invalid += [counter(player=0), {k:v for k,v in counter().items() if k != 'counter_kind'}]
        for step in invalid:
            with self.subTest(step=step), self.assertRaises(ValueError):
                gen.validate_counter_observation(step)
        for step in (counter(counter_kind='unknown'), counter(value=True), counter(value=-1)):
            with self.subTest(generated=step):
                with patch.object(gen, 'validate_counter_observation', wraps=gen.validate_counter_observation) as validate:
                    with self.assertRaisesRegex(ValueError, 'counter observations require'):
                        self.compile([step])
                validate.assert_called_once_with(step)


if __name__ == '__main__':
    unittest.main()
