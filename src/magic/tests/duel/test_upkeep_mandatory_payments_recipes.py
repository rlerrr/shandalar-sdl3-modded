"""Guard whole records and the new upkeep payment and phase compositions."""

import unittest

import upkeep_mandatory_payments_recipes as model


class MandatoryUpkeepTests(unittest.TestCase):
    def setUp(self):
        pins = model.profiles()
        cards = pins['sources'] | pins['witnesses']
        self.oracle = {name: pin['oracle'] for name, pin in cards.items()}
        self.rows = {name: pin['registry'] for name, pin in cards.items()}
        self.names = {row['csvid']: name for name, row in self.rows.items()}

    def board(self, csvid, variant):
        return model.trial(csvid, self.names[csvid], variant, self.rows, self.oracle)

    def test_full_record_and_exact_integer_version(self):
        record = self.oracle[self.names[model.MONUMENT]]
        shape = model.classify(record, model.MONUMENT)
        declaration = dict(family=model.FAMILY, version=2, params=shape,
                           oracle_text=record['oracle_text'], variants=['empty_1'])
        self.assertEqual(model.spec(declaration, record), shape | dict(family=model.FAMILY))
        with self.assertRaises(ValueError):
            model.spec(dict(declaration, version=2.0), record)
        with self.assertRaises(ValueError):
            model.classify(dict(record, oracle_text=record['oracle_text'].splitlines()[0]), model.MONUMENT)

    def test_arrows_three_real_costs_then_actual_untap_and_empty_upkeep(self):
        game = self.board(model.ARROWS, 'three_1')
        self.assertEqual(sum(row[:2] == ('activate', 'source') for row in game.steps), 3)
        twiddle = next(i for i, row in enumerate(game.steps) if row[:2] == ('cast', 'untap'))
        self.assertEqual(game.steps[twiddle + 1][0], 'assert_stack')
        self.assertIn(('can_activate', 'source', '', '', 0, 0, 0, 0, 0), game.steps[twiddle:])
        self.assertEqual(game.objects['source']['zone'], 'graveyard')
        self.assertIn(('assert_card', 'victim', '', 'minus1_counters', 0, 3, 0, 0, 0), game.steps)

    def test_new_sources_replay_real_actions_without_editing_pilot_bodies(self):
        for csvid, modes in model.FOLLOWERS.items():
            with self.subTest(csvid=csvid):
                game = self.board(csvid, modes[0] + '_0')
                ops = [row[0] for row in game.steps]
                self.assertEqual((ops.count('capture'), ops.count('restore'), ops.count('record_state')), (1, 1, 1))
                restored = ops.index('restore')
                recorded = ops.index('record_state')
                self.assertEqual(game.steps[1:recorded], game.steps[restored + 1:-1])
                self.assertEqual(ops[-1], 'assert_recorded_state')
        self.assertNotIn('capture', [row[0] for row in self.board(model.DEFENSE, 'two_0').steps])

    def test_vortex_paid_lifecycle_and_no_land_counter_expectation(self):
        game = self.board(model.VORTEX, 'paid_1')
        ops = [row[0] for row in game.steps]
        self.assertLess(ops.index('cast'), ops.index('announce_spell'))
        self.assertEqual(game.objects['cast_fee']['zone'], 'graveyard')
        self.assertEqual(game.objects['spare']['zone'], 'battlefield')
        self.assertEqual(game.objects['source']['zone'], 'battlefield')
        countered = self.board(model.VORTEX, 'no_land_1')
        self.assertEqual(countered.objects['source']['zone'], 'graveyard')

    def test_shisato_actual_damage_and_two_distinct_opponent_untaps(self):
        game = self.board(model.SHISATO, 'hit_0')
        ops = [row[0] for row in game.steps]
        damage = ops.index('combat_damage')
        missed = game.steps.index(('assert_card', 'enemy', '', 'tapped', 0, 1, 0, 0, 0), damage)
        recovered = game.steps.index(('assert_card', 'enemy', '', 'tapped', 0, 0, 0, 0, 0), missed)
        self.assertEqual(sum(row[0] == 'untap_step' and row[4] == 1 for row in game.steps[damage:recovered]), 2)
        self.assertEqual(game.objects['source']['zone'], 'graveyard')
        self.assertEqual(game.life, [19, 18])

    def test_automated_sacrifices_and_interchangeable_survivors_keep_legal_choices(self):
        for csvid, variant, payment in ((model.HARVESTER, 'hit_1', 'fee'), (model.SHISATO, 'hit_1', 'payment')):
            game = self.board(csvid, variant)
            self.assertEqual(game.objects['source']['zone'], 'graveyard')
            self.assertEqual(game.objects[payment]['zone'], 'battlefield')
            self.assertNotIn('attack', [row[0] for row in game.steps])
        game = self.board(model.MONUMENT, 'flying_1')
        self.assertEqual(game.objects['payment']['name'], game.objects['survivor']['name'])
        self.assertIn(('bind_permanent_copy', 'survivor', '', '', 1, self.rows[model.GIANT]['csvid'], 0, 0, 0), game.steps)
        game = self.board(model.DOOM, 'self_1')
        self.assertIn(('choose_target', 'source', '', '', 1, 0, 0, 0, 0), game.steps)

    def test_regeneration_is_cast_through_real_upkeep_priority_and_vortex_requires_pending_source(self):
        game = self.board(model.COLLAPSE, 'regeneration_1')
        choices = [row for row in game.steps if row[0] == 'choose_priority']
        self.assertEqual(choices, [('choose_priority', 'shield', '', '', 0, 0, 0, 0, 0)])
        self.assertEqual([row[1] for row in game.steps if row[0] == 'choose_mana_source'], ['regen_land_0', 'regen_land_1'])
        self.assertNotIn(('cast', 'shield'), [row[:2] for row in game.steps])
        same_controller = self.board(model.COLLAPSE, 'regeneration_0')
        self.assertEqual(same_controller.objects['shield']['player'], 0)
        self.assertIn(choices[0], same_controller.steps)
        self.assertEqual([row[1] for row in same_controller.steps if row[0] == 'choose_mana_source'], ['regen_land_0', 'regen_land_1'])
        game = self.board(model.VORTEX, 'no_land_1')
        i = next(i for i, row in enumerate(game.steps) if row[:2] == ('cast', 'source'))
        self.assertEqual(game.steps[i + 1], ('require_card', 'source', '', 'in_hand', 0, 0, 0, 0, 0))
