"""Guard printed identities and decisive actual upkeep/selection protocols."""

from copy import deepcopy
import unittest

import upkeep_control_and_selection_recipes as model


class ControlAndSelectionTests(unittest.TestCase):
    def setUp(self):
        fields = model.pins()['sources'] | model.pins()['witnesses']
        self.oracle = {name: row['oracle'] for name, row in fields.items()}
        self.rows = {name: row['registry'] for name, row in fields.items()}
        self.rows_by_id={row['csvid']:name for name,row in self.rows.items()}

    def scene(self, csvid, mode, actor):
        row, = (row for row in self.rows.values() if row['csvid'] == csvid)
        result = model.Scene(row, actor, mode, self.rows, self.oracle)
        result.play()
        return result

    def test_complete_record_and_variant_guard(self):
        self.assertEqual((len(model.MODES), len(model.ORIGINAL)), (28, 4))
        for row in model.pins()['sources'].values():
            record, csvid = row['oracle'], row['registry']['csvid']
            shape = model.classify(record, csvid)
            declaration = dict(family=model.FAMILY, version=2, params=shape,
                               oracle_text=record['oracle_text'], variants=model.variants(shape))
            self.assertEqual(model.spec(declaration, record)['csvid'], csvid)
            altered = deepcopy(record)
            altered['oracle_text'] += '\nDraw a card.'
            with self.assertRaises(ValueError):
                model.spec(declaration, altered)

    def test_preserved_cancel_seat(self):
        for csvid in (model.CRYPTOPLASM, model.DOMINUS):
            result = self.scene(csvid, 'decline', 1)
            typed = list(model.shaped_steps(result.steps))
            self.assertEqual([row['player'] for row in typed if row['op'] == 'choose_cancel_target'], [1])

    def test_each_source_pays_and_uses_real_actions(self):
        for csvid in model.MODES:
            for mode, actor in model.mode_seats(csvid):
                result = self.scene(csvid, mode, actor)
                self.assertEqual(sum(row[:2] == ('cast', 'source') for row in result.steps), 1)
                self.assertFalse([row for row in result.steps if row[0].startswith('set_') and row[0] != 'set_mana'])
                self.assertTrue(any(row[0] in ('upkeep_step', 'combat_damage', 'play_land') for row in result.steps))

    def test_library_search_and_order(self):
        for actor in (0, 1):
            result = self.scene(model.KINDRED, 'ordered_bottom', actor)
            self.assertEqual(result.zones[actor]['library'], ['behind', 'rest_3', 'rest_2', 'rest_1', 'rest_0'])
            result = self.scene(model.TAX, 'one', actor)
            self.assertEqual(result.zones[actor]['hand'], ['forest'])
            self.assertEqual(result.shuffles[actor], 1)
            result = self.scene(model.OATH, 'enemy_search', actor)
            self.assertIn(f'find_{1-actor}', result.zones[1-actor]['battlefield'])
            self.assertEqual(result.shuffles[1-actor], 1)

    def test_actual_upkeep_movement_and_copy(self):
        for actor in (0, 1):
            result = self.scene(model.CRYPTOPLASM, 'copy_again', actor)
            self.assertEqual(result.cards['source'][0], 'Wind Drake')
            self.assertEqual([row[4] for row in result.steps if row[0] == 'upkeep_step'], [1-actor, actor] * 2)
            result = self.scene(model.KARONA, 'both_upkeeps', actor)
            self.assertIn('source', result.zones[actor]['battlefield'])
            self.assertNotIn('source', result.zones[1-actor]['battlefield'])
            self.assertEqual(result.life, [15, 15])

    def test_independent_pt_rampage_and_expiry(self):
        for actor in (0, 1):
            result = self.scene(model.GABRIEL, 'rampage', actor)
            boosts = [row[5] for row in result.steps if row[:4] == ('assert_card', 'source', '', 'power')]
            self.assertIn(7, boosts)
            self.assertIn('source', result.zones[actor]['hand'])
            self.assertIn(('cast', 'bounce'), [row[:2] for row in result.steps])
            result = self.scene(model.ADVOKIST, 'expiry', actor)
            self.assertEqual(result.life[actor], 14)
            self.assertEqual(sum(row[0] == 'assert_counter' for row in result.steps), 2)

    def test_extra_land_allowance_and_timing(self):
        for actor in (0, 1):
            result = self.scene(model.ORRERY, 'additional_land_enemy', actor)
            self.assertEqual([row[5] for row in result.steps if row[0] == 'play_land'], [1, 1, 0])
            self.assertEqual(result.zones[1-actor]['battlefield'], ['land_0', 'land_1'])
            result = self.scene(model.CHAOS, 'fresh', actor)
            self.assertEqual([row[5] for row in result.steps if row[0] == 'attack'], [0])


    def test_orrery_refreshes_real_land_allowance(self):
        for actor in (0,1):
            for mode in ('additional_land','additional_land_enemy'):
                board=self.scene(model.ORRERY,mode,actor)
                self.assertFalse([row for row in board.setup if row[2]==1 and 'Land' in self.oracle[self.rows_by_id[row[3]]]['type_line']])
                plays=[i for i,row in enumerate(board.steps) if row[0]=='play_land']
                self.assertEqual([board.steps[i][5] for i in plays],[1,1,0])
                self.assertTrue(all(board.steps[i-1][0]=='refresh' for i in plays[1:]))

    def test_preserve_actual_reveal_acknowledgments(self):
        for actor in (0,1):
            for mode in ('both_creatures','noncreature'):
                board=self.scene(model.PRESERVE,mode,actor)
                self.assertEqual(len([row for row in board.steps if row[0]=='choose_dialog']),2 if actor==0 else 0)

    def test_halfdane_samples_persistent_actual_pump(self):
        for actor in (0,1):
            board=self.scene(model.HALFDANE,'pumped',actor)
            self.assertEqual(board.cards['growth'][0],'Oakenform')
            self.assertIn('growth',board.zones[actor]['battlefield'])
            cast=next(i for i,row in enumerate(board.steps) if row[:2]==('cast','growth'))
            first_turn=next(i for i,row in enumerate(board.steps) if row[0]=='advance_turn')
            self.assertLess(cast,first_turn)
            self.assertEqual([row[5] for row in board.steps if row[:4]==('assert_card','source','','power')],[6,6])

if __name__ == '__main__':
    unittest.main()
