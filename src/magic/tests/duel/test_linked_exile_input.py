"""Validate the explicit two-shape linked-card input contract and archive encoding."""
from contextlib import closing
import unittest
import generate_cases as gen
from case_archive import CaseArchiveReader
import test_internal_effect_actions as support


def choice(**changes):
    return dict(op='choose_exiled_card_or_notice', player=0, value=106,
                zone_prompt='Card cards exiled by Shelldock Isle',
                empty_notice='No Card cards have been exiled by Air Elemental.') | changes


class LinkedExileInputTest(unittest.TestCase):
    def test_exact_prompts_and_actor_survive_production_archive_encoding(self):
        for player in (0, 1):
            with self.subTest(player=player):
                step = choice(player=player)
                output = support.InternalEffectActionTests.compile(self, [step])
                with closing(CaseArchiveReader(output / 'duel_cases.bin')) as archive:
                    body = archive.load(archive.names.index('InternalEffectGenerated'))
                self.assertEqual(body[2][0], ('choose_exiled_card_or_notice', '',
                    step['empty_notice'], step['zone_prompt'], player, 106, 0, 0, 0))

    def test_missing_or_unrelated_fields_are_rejected(self):
        good = choice()
        for field in good:
            with self.subTest(missing=field), self.assertRaises(ValueError):
                gen.validate_exiled_card_or_notice({k:v for k,v in good.items() if k != field}, {106})
        for field in ('ref', 'other', 'property', 'index', 'zone', 'color'):
            with self.subTest(extra=field), self.assertRaises(ValueError):
                gen.validate_exiled_card_or_notice(good | {field:0}, {106})

    def test_only_explicit_actors_registered_cards_and_bounded_exact_notices_are_accepted(self):
        for field, values in (
            ('player', (-1, 2, True, False, 0.0, '0', None)),
            ('value', (-1, 999999, True, False, 106.0, '106', None)),
            ('zone_prompt', ('', None, 1, 'x\ny', 'x\ry', 'x\0y', 'x'*128, 'é'*64)),
            ('empty_notice', ('', None, 1, 'Pay mana.', 'No Card cards have been exiled by .',
                              'No Card cards have been exiled by A.\nCancel',
                              'No Card cards have been exiled by A.\0',
                              'No Card cards have been exiled by '+'x'*128+'.'))):
            for value in values:
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    gen.validate_exiled_card_or_notice(choice(**{field:value}), {106})


if __name__ == '__main__':
    unittest.main()
